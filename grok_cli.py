#!/usr/bin/env python3
"""
Grok CLI - Versão com comandos slash e loop robusto
Projeto comunitário - Feito do zero
"""

import os
import sys
import argparse
from getpass import getpass

try:
    from xai_sdk import Client
    from xai_sdk.chat import user, system
except ImportError:
    print("❌ SDK não encontrado. Rode: pip install xai-sdk")
    sys.exit(1)


def get_api_key():
    """Obtém a API key de forma segura"""
    api_key = os.getenv("XAI_API_KEY")
    if not api_key:
        print("🔑 XAI_API_KEY não encontrada.")
        api_key = getpass("Cole sua xAI API Key aqui: ").strip()
        if not api_key:
            print("❌ API Key é obrigatória.")
            sys.exit(1)
    return api_key


def print_help():
    """Mostra os comandos disponíveis"""
    print("\n📋 Comandos disponíveis:")
    print("   /quit  ou /exit  → Sai da aplicação")
    print("   /clear          → Limpa o histórico da conversa")
    print("   /help           → Mostra esta ajuda")
    print("   (qualquer outra coisa é enviada para o Grok)\n")


def main():
    api_key = get_api_key()
    client = Client(api_key=api_key)

    parser = argparse.ArgumentParser(description="Grok CLI - Com comandos slash")
    parser.add_argument("prompt", nargs="?", help="Mensagem para o Grok (modo one-shot)")
    parser.add_argument("--model", default="grok-4", help="Modelo a usar (ex: grok-4)")
    args = parser.parse_args()

    # Configura o chat
    chat = client.chat.create(model=args.model)
    chat.append(system("Você é o Grok, criado pela xAI. Seja útil, verdadeiro e com bom humor."))

    if args.prompt:
        # Modo one-shot (não muda)
        chat.append(user(args.prompt))
        print("\n🤖 Grok está pensando...\n")
        print("🤖 Grok: ", end="", flush=True)
        for response, chunk in chat.stream():
            if chunk.content:
                print(chunk.content, end="", flush=True)
        print("\n")
        chat.append(response)
        return  # sai depois do one-shot

    # ====================== MODO INTERATIVO ======================
    print("🚀 Grok CLI iniciado! Digite /help para ver os comandos.")
    print("   (Use /quit para sair)\n")

    while True:
        try:
            user_input = input("👤 Você: ").strip()

            # ====================== COMANDOS SLASH ======================
            if user_input.startswith("/"):
                cmd = user_input.lower()
                if cmd in ["/quit", "/exit"]:
                    print("👋 Até a próxima! Saindo da aplicação...")
                    break
                elif cmd == "/clear":
                    chat = client.chat.create(model=args.model)  # recria o chat limpo
                    chat.append(system("Você é o Grok, criado pela xAI. Seja útil, verdadeiro e com bom humor."))
                    print("🧹 Histórico da conversa foi limpo!\n")
                    continue
                elif cmd == "/help":
                    print_help()
                    continue
                else:
                    print("❌ Comando desconhecido. Digite /help para ver os disponíveis.\n")
                    continue

            # ====================== COMANDO NORMAL (envia para Grok) ======================
            if not user_input:
                continue

            # Aceita também os comandos antigos sem barra (compatibilidade)
            if user_input.lower() in ["quit", "exit", "sair"]:
                print("👋 Até a próxima! Saindo da aplicação...")
                break

            chat.append(user(user_input))
            print("🤖 Grok: ", end="", flush=True)

            # Streaming da resposta
            for response, chunk in chat.stream():
                if chunk.content:
                    print(chunk.content, end="", flush=True)
            print("\n")

            # Adiciona a resposta completa ao histórico
            chat.append(response)

        except KeyboardInterrupt:
            print("\n\n👋 Interrompido pelo usuário. Use /quit para sair corretamente.")
            continue  # não sai do loop
        except Exception as e:
            print(f"\n❌ Erro inesperado: {e}")
            print("   A aplicação continua rodando. Tente novamente.\n")
            continue  # mantém o loop vivo


if __name__ == "__main__":
    main()
