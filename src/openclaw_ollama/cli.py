from __future__ import annotations

import argparse
import textwrap

from openclaw_ollama.agent import OllamaClient, OllamaError, run_command


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="openclaw-ollama",
        description="Run a local shell agent backed by Ollama with approval before every command.",
    )
    parser.add_argument("goal", help="Task or objective for the agent.")
    parser.add_argument("--model", default="llama3.1", help="Ollama model name.")
    parser.add_argument(
        "--host",
        default="http://localhost:11434",
        help="Base URL for the Ollama server.",
    )
    parser.add_argument(
        "--max-steps",
        type=int,
        default=8,
        help="Maximum number of command proposal rounds.",
    )
    return parser


def main() -> int:
    args = build_parser().parse_args()
    client = OllamaClient(model=args.model, host=args.host)

    transcript: list[str] = [f"User goal: {args.goal}"]

    for step in range(1, args.max_steps + 1):
        prompt = "\n".join(transcript)
        try:
            decision = client.decide(prompt)
        except OllamaError as exc:
            print(f"Error: {exc}")
            return 1

        print(f"\nStep {step}")
        if decision.thought:
            print(f"Reasoning: {decision.thought}")

        if decision.action == "final":
            print(f"Final: {decision.summary or 'Done.'}")
            return 0

        if not decision.command:
            print("Error: model requested a command step without a command.")
            return 1

        approved_command = ask_for_confirmation(decision.command)
        if approved_command is None:
            print("Execution cancelled by user.")
            return 130

        result = run_command(approved_command)
        print_result(result)

        transcript.extend(
            [
                f"Assistant proposed command: {decision.command}",
                f"User approved command: {approved_command}",
                f"Command exit code: {result.returncode}",
                f"Command stdout:\n{truncate_text(result.stdout)}",
                f"Command stderr:\n{truncate_text(result.stderr)}",
            ]
        )

    print("Stopped: max steps reached before the model returned a final answer.")
    return 2


def ask_for_confirmation(command: str) -> str | None:
    print(f"Proposed command:\n  {command}")
    while True:
        choice = input("[y] run, [e] edit, [n] skip, [q] quit: ").strip().lower()
        if choice == "y":
            return command
        if choice == "e":
            edited = input("Enter the command to run: ").strip()
            if edited:
                return edited
            print("No command entered.")
            continue
        if choice == "n":
            return None
        if choice == "q":
            return None
        print("Invalid option.")


def print_result(result) -> None:
    print(f"Exit code: {result.returncode}")
    if result.stdout.strip():
        print("stdout:")
        print(indent_block(truncate_text(result.stdout)))
    if result.stderr.strip():
        print("stderr:")
        print(indent_block(truncate_text(result.stderr)))


def truncate_text(text: str, limit: int = 4000) -> str:
    cleaned = text.strip()
    if len(cleaned) <= limit:
        return cleaned
    return cleaned[:limit] + "\n...[truncated]"


def indent_block(text: str) -> str:
    return textwrap.indent(text or "<empty>", prefix="  ")


if __name__ == "__main__":
    raise SystemExit(main())
