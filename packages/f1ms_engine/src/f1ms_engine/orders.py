"""Full AST parser and evaluator for Pit Wall conditional orders (*str.txt)."""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Any

from f1ms_engine.models import Compound, EngineMode, ErsMode, PaceMode


class OrderSyntaxError(ValueError):
    """Raised when a *str.txt conditional order cannot be parsed."""


# --- Lexer ---

_TOKEN_SPEC = [
    ("SPACE", r"[ \t]+"),
    ("LPAREN", r"\("),
    ("RPAREN", r"\)"),
    ("OP", r"==|!=|<=|>=|<|>"),
    ("PLUS", r"\+"),
    ("MINUS", r"-"),
    ("NUMBER", r"\d+(?:\.\d+)?"),
    ("IDENT", r"[A-Za-z_][A-Za-z0-9_]*"),
]
_TOKEN_RE = re.compile("|".join(f"(?P<{name}>{pattern})" for name, pattern in _TOKEN_SPEC))


@dataclass(slots=True)
class Token:
    kind: str
    value: str


def tokenize(expr: str) -> list[Token]:
    tokens: list[Token] = []
    pos = 0
    while pos < len(expr):
        m = _TOKEN_RE.match(expr, pos)
        if not m:
            raise OrderSyntaxError(f"Carácter inesperado '{expr[pos]}' en '{expr}'.")
        kind = m.lastgroup or ""
        val = m.group()
        pos = m.end()
        if kind == "SPACE":
            continue
        upper = val.upper()
        if kind == "IDENT" and upper in ("AND", "OR", "NOT", "TRUE", "FALSE"):
            tokens.append(Token(upper, upper))
        else:
            tokens.append(Token(kind, val))
    return tokens


# --- AST Nodes ---


class ExprNode:
    def evaluate(self, ctx: dict[str, Any]) -> Any:
        raise NotImplementedError


@dataclass(slots=True)
class LiteralNode(ExprNode):
    value: Any

    def evaluate(self, ctx: dict[str, Any]) -> Any:
        return self.value


@dataclass(slots=True)
class VarNode(ExprNode):
    name: str

    def evaluate(self, ctx: dict[str, Any]) -> Any:
        upper = self.name.upper()
        if upper in ctx:
            return ctx[upper]
        # Treat known enum literals (compounds, weather, etc.) as string constants
        return self.name


@dataclass(slots=True)
class UnaryNotNode(ExprNode):
    operand: ExprNode

    def evaluate(self, ctx: dict[str, Any]) -> bool:
        return not bool(self.operand.evaluate(ctx))


@dataclass(slots=True)
class BinaryBoolNode(ExprNode):
    op: str  # AND | OR
    left: ExprNode
    right: ExprNode

    def evaluate(self, ctx: dict[str, Any]) -> bool:
        if self.op == "AND":
            return bool(self.left.evaluate(ctx)) and bool(self.right.evaluate(ctx))
        return bool(self.left.evaluate(ctx)) or bool(self.right.evaluate(ctx))


@dataclass(slots=True)
class CompareNode(ExprNode):
    op: str
    left: ExprNode
    right: ExprNode

    def evaluate(self, ctx: dict[str, Any]) -> bool:
        lv = self.left.evaluate(ctx)
        rv = self.right.evaluate(ctx)
        if isinstance(lv, str) and isinstance(rv, str):
            lv, rv = lv.upper(), rv.upper()
        if self.op == "==":
            return lv == rv
        if self.op == "!=":
            return lv != rv
        try:
            lf = float(lv)
            rf = float(rv)
        except (TypeError, ValueError):
            return False
        if self.op == "<":
            return lf < rf
        if self.op == "<=":
            return lf <= rf
        if self.op == ">":
            return lf > rf
        if self.op == ">=":
            return lf >= rf
        return False


@dataclass(slots=True)
class ArithNode(ExprNode):
    op: str  # + | -
    left: ExprNode
    right: ExprNode

    def evaluate(self, ctx: dict[str, Any]) -> float:
        lf = float(self.left.evaluate(ctx))
        rf = float(self.right.evaluate(ctx))
        return lf + rf if self.op == "+" else lf - rf


MAX_ORDER_LENGTH = 512
MAX_EXPR_DEPTH = 32
MAX_ORDERS_PER_SHEET = 60


class _ExprParser:
    def __init__(self, tokens: list[Token]) -> None:
        self.tokens = tokens
        self.idx = 0
        self.depth = 0

    def _enter(self) -> None:
        self.depth += 1
        if self.depth > MAX_EXPR_DEPTH:
            raise OrderSyntaxError(
                f"Expresión demasiado anidada (máximo {MAX_EXPR_DEPTH} niveles)."
            )

    def _exit(self) -> None:
        self.depth -= 1

    def peek(self) -> Token | None:
        return self.tokens[self.idx] if self.idx < len(self.tokens) else None

    def consume(self, expected_kind: str | None = None) -> Token:
        tok = self.peek()
        if tok is None:
            raise OrderSyntaxError("Fin inesperado de la condición.")
        if expected_kind and tok.kind != expected_kind:
            raise OrderSyntaxError(f"Se esperaba {expected_kind} pero apareció '{tok.value}'.")
        self.idx += 1
        return tok

    def parse(self) -> ExprNode:
        node = self.parse_or()
        if self.peek() is not None:
            raise OrderSyntaxError(f"Token sobrante '{self.peek().value}'.")  # type: ignore[union-attr]
        return node

    def parse_or(self) -> ExprNode:
        node = self.parse_and()
        while (tok := self.peek()) and tok.kind == "OR":
            self.consume("OR")
            node = BinaryBoolNode("OR", node, self.parse_and())
        return node

    def parse_and(self) -> ExprNode:
        node = self.parse_not()
        while (tok := self.peek()) and tok.kind == "AND":
            self.consume("AND")
            node = BinaryBoolNode("AND", node, self.parse_not())
        return node

    def parse_not(self) -> ExprNode:
        if (tok := self.peek()) and tok.kind == "NOT":
            self.consume("NOT")
            self._enter()
            try:
                return UnaryNotNode(self.parse_not())
            finally:
                self._exit()
        return self.parse_comparison()

    def parse_comparison(self) -> ExprNode:
        left = self.parse_arith()
        if (tok := self.peek()) and tok.kind == "OP":
            op = self.consume("OP").value
            right = self.parse_arith()
            return CompareNode(op, left, right)
        return left

    def parse_arith(self) -> ExprNode:
        node = self.parse_primary()
        while (tok := self.peek()) and tok.kind in ("PLUS", "MINUS"):
            op = self.consume().value
            node = ArithNode(op, node, self.parse_primary())
        return node

    def parse_primary(self) -> ExprNode:
        tok = self.peek()
        if tok is None:
            raise OrderSyntaxError("Expresión vacía o incompleta.")
        if tok.kind == "LPAREN":
            self.consume("LPAREN")
            self._enter()
            try:
                node = self.parse_or()
            finally:
                self._exit()
            self.consume("RPAREN")
            return node
        if tok.kind == "NUMBER":
            self.consume("NUMBER")
            return LiteralNode(float(tok.value) if "." in tok.value else int(tok.value))
        if tok.kind == "TRUE":
            self.consume("TRUE")
            return LiteralNode(True)
        if tok.kind == "FALSE":
            self.consume("FALSE")
            return LiteralNode(False)
        if tok.kind == "IDENT":
            self.consume("IDENT")
            return VarNode(tok.value)
        raise OrderSyntaxError(f"Token no válido en condición: '{tok.value}'.")


@dataclass(slots=True)
class OrderAction:
    kind: str  # PIT | PACE | ERS | ENGINE | TEAM_ORDER | RETIRE
    seat: int | None  # 1, 2, or None (both / team-wide)
    value: str
    extra_fuel_kg: float | None = None


@dataclass(slots=True)
class CompiledOrder:
    index: int
    raw: str
    once: bool
    condition: ExprNode
    action: OrderAction


_COMPOUND_LOOKUP = {c.value.upper(): c.value for c in Compound}
_PACE_LOOKUP = {p.value.upper(): p.value for p in PaceMode}
_ERS_LOOKUP = {e.value.upper(): e.value for e in ErsMode}
_ENGINE_LOOKUP = {e.value.upper(): e.value for e in EngineMode}


def _parse_action(action_str: str) -> tuple[bool, OrderAction]:
    parts = action_str.strip().split()
    if not parts:
        raise OrderSyntaxError("Acción vacía después de THEN.")
    once = False
    if parts[0].upper() == "ONCE":
        once = True
        parts = parts[1:]
    if not parts:
        raise OrderSyntaxError("Falta la acción después de ONCE.")

    verb = parts[0].upper()

    def _extract_seat(tokens: list[str]) -> tuple[int | None, list[str]]:
        if len(tokens) >= 2 and tokens[0].upper() == "CAR" and tokens[1] in ("1", "2"):
            return int(tokens[1]), tokens[2:]
        return None, tokens

    if verb == "PIT":
        seat, rest = _extract_seat(parts[1:])
        if not rest:
            raise OrderSyntaxError("PIT requiere un compuesto (Soft, Medium, Hard, Inter, Wet).")
        comp = _COMPOUND_LOOKUP.get(rest[0].upper())
        if not comp:
            raise OrderSyntaxError(f"Compuesto desconocido en PIT: '{rest[0]}'.")
        fuel: float | None = None
        if len(rest) >= 2:
            try:
                fuel = float(rest[1])
            except ValueError as exc:
                raise OrderSyntaxError(f"Cantidad de combustible inválida en PIT: '{rest[1]}'.") from exc
            if not (0.0 <= fuel <= 115.0):
                raise OrderSyntaxError(f"Combustible extra en PIT fuera de rango (0–115 kg): '{fuel}'.")
        return once, OrderAction(kind="PIT", seat=seat, value=comp, extra_fuel_kg=fuel)

    if verb == "PACE":
        seat, rest = _extract_seat(parts[1:])
        if not rest or rest[0].upper() not in _PACE_LOOKUP:
            raise OrderSyntaxError("PACE requiere Conserve, Standard, Push o Attack.")
        return once, OrderAction(kind="PACE", seat=seat, value=_PACE_LOOKUP[rest[0].upper()])

    if verb == "ERS":
        seat, rest = _extract_seat(parts[1:])
        if not rest or rest[0].upper() not in _ERS_LOOKUP:
            raise OrderSyntaxError("ERS requiere Harvest, Neutral, Overtake o Deploy.")
        return once, OrderAction(kind="ERS", seat=seat, value=_ERS_LOOKUP[rest[0].upper()])

    if verb == "ENGINE":
        seat, rest = _extract_seat(parts[1:])
        if not rest or rest[0].upper() not in _ENGINE_LOOKUP:
            raise OrderSyntaxError("ENGINE requiere Safe, Standard o Push.")
        return once, OrderAction(kind="ENGINE", seat=seat, value=_ENGINE_LOOKUP[rest[0].upper()])

    if verb == "TEAM_ORDER":
        if len(parts) < 2 or parts[1].upper() not in ("SWAP", "HOLD", "FREE"):
            raise OrderSyntaxError("TEAM_ORDER requiere Swap, Hold o Free.")
        return once, OrderAction(kind="TEAM_ORDER", seat=None, value=parts[1].capitalize())

    if verb == "RETIRE":
        seat, _ = _extract_seat(parts[1:])
        return once, OrderAction(kind="RETIRE", seat=seat, value="RETIRE")

    raise OrderSyntaxError(f"Acción desconocida '{verb}'.")


def parse_order(line: str, index: int = 0) -> CompiledOrder:
    """Compile a single 'IF <expr> THEN [ONCE] <action>' line into an AST."""
    text = line.strip()
    if len(text) > MAX_ORDER_LENGTH:
        raise OrderSyntaxError(f"Orden demasiado larga (máximo {MAX_ORDER_LENGTH} caracteres).")
    m = re.match(r"^IF\s+(.+?)\s+THEN\s+(.+)$", text, flags=re.IGNORECASE)
    if not m:
        raise OrderSyntaxError(f"Sintaxis inválida (se esperaba 'IF ... THEN ...'): {text}")
    cond_str, action_str = m.group(1), m.group(2)
    tokens = tokenize(cond_str)
    ast = _ExprParser(tokens).parse()
    once, action = _parse_action(action_str)
    return CompiledOrder(index=index, raw=text, once=once, condition=ast, action=action)


def compile_orders(lines: list[str]) -> list[CompiledOrder]:
    """Compile all non-empty, non-comment order lines."""
    compiled: list[CompiledOrder] = []
    for idx, raw in enumerate(lines):
        stripped = raw.strip()
        if not stripped or stripped.startswith("#") or stripped.startswith("//"):
            continue
        if len(compiled) >= MAX_ORDERS_PER_SHEET:
            raise OrderSyntaxError(f"Máximo de {MAX_ORDERS_PER_SHEET} órdenes condicionales por estrategia excedido.")
        compiled.append(parse_order(stripped, index=idx))
    return compiled


def evaluate_orders(
    orders: list[CompiledOrder],
    seat: int,
    ctx: dict[str, Any],
    fired_once_keys: set[tuple[int, int]],
) -> list[OrderAction]:
    """Evaluate compiled AST orders for a given car seat, honoring ONCE semantics."""
    triggered: list[OrderAction] = []
    for order in orders:
        if order.action.seat is not None and order.action.seat != seat:
            continue
        key = (order.index, seat)
        if order.once and key in fired_once_keys:
            continue
        if bool(order.condition.evaluate(ctx)):
            triggered.append(order.action)
            if order.once:
                fired_once_keys.add(key)
    return triggered
