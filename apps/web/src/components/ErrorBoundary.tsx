import React from "react";
import { AlertTriangle, RotateCcw } from "lucide-react";

interface Props {
  children: React.ReactNode;
}

interface State {
  hasError: boolean;
  errorMessage: string;
}

export class ErrorBoundary extends React.Component<Props, State> {
  constructor(props: Props) {
    super(props);
    this.state = { hasError: false, errorMessage: "" };
  }

  static getDerivedStateFromError(error: Error): State {
    return {
      hasError: true,
      errorMessage: error?.message || "Error inesperado renderizando la vista.",
    };
  }

  componentDidCatch(error: Error): void {
    // Keep console diagnostics for developers without crashing the entire shell
    console.error("F1MS UI ErrorBoundary caught:", error);
  }

  handleReset = (): void => {
    this.setState({ hasError: false, errorMessage: "" });
  };

  render(): React.ReactNode {
    if (this.state.hasError) {
      return (
        <div className="card" role="alert" style={{ borderLeft: "4px solid var(--f1-red)" }}>
          <div className="card-header">
            <h3 className="card-title">
              <AlertTriangle size={18} color="#e10600" /> Se produjo un error en esta pantalla
            </h3>
          </div>
          <p style={{ color: "var(--text-muted)", fontSize: "0.86rem", marginTop: 0 }}>
            {this.state.errorMessage}
          </p>
          <div style={{ display: "flex", gap: 8 }}>
            <button className="btn btn-sm btn-primary" onClick={this.handleReset}>
              <RotateCcw size={13} /> Reintentar vista
            </button>
            <button className="btn btn-sm" onClick={() => window.location.reload()}>
              Recargar aplicación
            </button>
          </div>
        </div>
      );
    }
    return this.props.children;
  }
}
