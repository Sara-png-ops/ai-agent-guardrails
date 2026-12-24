"""CLI: python main.py "Company" [--email someone@example.com]"""
import argparse, logging
from agent import research, send_email
from guardrails import Guard, GuardrailError
from report import markdown

def main():
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(name)s: %(message)s")
    p = argparse.ArgumentParser()
    p.add_argument("company")
    p.add_argument("--email")
    args = p.parse_args()
    guard = Guard()
    try:
        brief = markdown(research(args.company, print, guard))
        print(brief)
        if args.email:
            action = guard.propose("send_email", send_email, to=args.email,
                                   subject=f"Research brief: {args.company}", body=brief)
            print("\nPENDING APPROVAL (simulated email):", action.args)
            try:
                ok = input("Approve? [y/N] ").strip().lower() == "y"
            except (EOFError, KeyboardInterrupt):
                ok = False
            print(guard.decide(action, ok) or "Rejected. Nothing was sent.")
    except GuardrailError as e:
        print("STOPPED:", e)
        raise SystemExit(2)
    finally:
        print(guard.summary())

if __name__ == "__main__":
    main()
