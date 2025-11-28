import subprocess
import sys
import os

def verificar_dependencias():
    """Verifica se as dependências estão instaladas"""
    try:
        import streamlit
        import pandas
        import plotly
        import numpy
        import openpyxl
        print("✅ Todas as dependências estão instaladas!")
        return True
    except ImportError as e:
        print(f"❌ Dependência faltando: {e}")
        print("Execute: pip install -r requirements.txt")
        return False

def executar_dashboard():
    """Executa o dashboard Streamlit"""
    print("🚀 Iniciando Dashboard de Gastos dos Senadores...")
    print("🌐 O dashboard será aberto no seu navegador em: http://localhost:8501")
    print("⏹️  Para parar o dashboard, pressione Ctrl+C")
    
    try:
        subprocess.run([
            sys.executable, "-m", "streamlit", "run", "dashboard_senadores.py",
            "--server.port", "8501",
            "--server.headless", "false"
        ])
    except KeyboardInterrupt:
        print("\n👋 Dashboard finalizado!")

def main():
    print("=" * 50)
    print("📊 Dashboard de Gastos dos Senadores")
    print("=" * 50)
    
    # Verificar dependências
    if not verificar_dependencias():
        return
    
    # Executar dashboard
    executar_dashboard()

if __name__ == "__main__":
    main()