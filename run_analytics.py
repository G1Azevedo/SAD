import subprocess
import sys
import os

def checar_modulos():
    """Verifica se as dependências estão instaladas"""
    try:
        import streamlit
        import pandas
        import plotly
        import numpy
        import openpyxl
        print("✅ Todos os módulos necessários foram carregados com sucesso.")
        return True
    except ImportError as e:
        print(f"❌ Módulo ausente: {e}")
        print("Execute: pip install -r requirements.txt")
        return False

def iniciar_aplicacao_web():
    """Executa o dashboard Streamlit"""
    print("🚀 Inicializando o Relatório de Transparência...")
    print("🌐 O relatório será exibido no navegador: http://localhost:8501")
    print("⏹️  Para encerrar a aplicação, use Ctrl+C")
    
    try:
        subprocess.run([
            sys.executable, "-m", "streamlit", "run", "analysis_report.py",
            "--server.port", "8501",
            "--server.headless", "false"
        ])
    except KeyboardInterrupt:
        print("\n👋 Aplicação encerrada!")

def ponto_de_entrada():
    print("=" * 50)
    print("📊 Painel de Análise de Despesas Parlamentares")
    print("=" * 50)
    
    # Verificar dependências
    if not checar_modulos():
        return
    
    # Executar dashboard
    iniciar_aplicacao_web()

if __name__ == "__main__":
    ponto_de_entrada()