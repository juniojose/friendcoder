#!/usr/bin/env python3
"""
Grok CLI - Versão estável com /c (command)
"""

import os
import sys
import subprocess
import argparse
from getpass import getpass

try:
    from xai_sdk import Client
    from xai_sdk.chat import user, system
except ImportError:
    print("❌ SDK não encontrado. Rode: pip install xai-sdk")
    sys.exit(1)


def get_api_key():
    api_key = os.getenv("XAI_API_KEY")
    if not api_key:
        print("🔑 XAI_API_KEY não encontrada.")
        api_key = getpass("Cole sua xAI API Key aqui: ").strip()
        if not api_key:
            print("❌ API Key é obrigatória.")
            sys.exit(1)
    return api_key


def run_shell(command: str) -> str:
    """Executa comando shell com melhor tratamento."""
    try:
        current_dir = os.getcwd()
        print(f"📂 Diretório: {current_dir}")

        result = subprocess.run(
            command, 
            shell=True, 
            capture_output=True, 
            text=True, 
            timeout=30, 
            cwd=current_dir
        )
        
        output = result.stdout.strip()
        error = result.stderr.strip()

        if result.returncode != 0:
            return f"❌ Erro (código {result.returncode}):\n{error or output or 'Sem saída'}"
        
        return output if output else "✅ Comando executado com sucesso (sem saída)."
    
    except subprocess.TimeoutExpired:
        return "❌ Timeout: comando demorou mais de 30 segundos."
    except Exception as e:
        return f"❌ Erro ao executar comando: {e}"


def main():
    api_key = get_api_key()
    client = Client(api_key=api_key)

    parser = argparse.ArgumentParser(description="Grok CLI")
    parser.add_argument("--model", default="grok-4", help="Modelo")
    args = parser.parse_args()

    chat = client.chat.create(model=args.model)
    chat.append(system("Você é o Grok, útil, direto e com bom humor."))

    print("🚀 Grok CLI - Versão estável")
    print("   Comandos especiais:")
    print("     /quit          → sair")
    print("     /clear         → limpar histórico")
    print("     /c <comando>   → executar no terminal (ex: /c ls -la)")
    print("     /help          → esta ajuda\n")

    while True:
        try:
            user_input = input("👤 Você: ").strip()
            if not user_input:
                continue

            if user_input.startswith("/"):
                parts = user_input.split(maxsplit=1)
                cmd = parts[0].lower()

                if cmd in ["/quit", "/exit"]:
                    print("👋 Saindo...")
                    break
                elif cmd == "/clear":
                    chat = client.chat.create(model=args.model)
                    chat.append(system("Você é o Grok..."))
                    print("🧹 Histórico limpo!\n")
                    continue
                elif cmd == "/help":
                    print("\nUse /c <comando> para executar comandos no terminal.\n")
                    continue
                elif cmd == "/c":
                    if len(parts) < 2:
                        print("❌ Use: /c <comando>\nExemplo: /c ls -la\n")
                        continue
                    
                    shell_cmd = parts[1]
                    print(f"🔧 Executando: {shell_cmd}")
                    result = run_shell(shell_cmd)
                    print(result)
                    print()   # linha em branco
                    continue

            # Modo conversa normal
            chat.append(user(user_input))
            print("🤖 Grok: ", end="", flush=True)
            for resp, chunk in chat.stream():
                if chunk.content:
                    print(chunk.content, end="", flush=True)
            print("\n")
            chat.append(resp)

        except KeyboardInterrupt:
            print("\n\n👋 Use /quit para sair corretamente.")
            continue
        except Exception as e:
            print(f"\n❌ Erro: {e}\n")
            continue


if __name__ == "__main__":
    main()
