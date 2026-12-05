import argparse
import db
import model


def build_parser():
    parser = argparse.ArgumentParser(prog="expense")
    sub = parser.add_subparsers(dest="command", required=True)

    add = sub.add_parser("add", help="add an expense")
    add.add_argument("amount", type=float)
    add.add_argument("description")

    sub.add_parser("list", help="show all expenses")

    fix = sub.add_parser("fix", help="correct an expense's category")
    fix.add_argument("id", type=int)
    fix.add_argument("category")

    sub.add_parser("summary", help="total spending per category")
    return parser


def known_categories(conn):
    return {c for _, c in model.SEED + db.labeled_examples(conn)}


def confirm_new(category, known):
    if category in known:
        return True
    reply = input(f"'{category}' is a new category. Create it? [y/N] ")
    return reply.strip().lower() == "y"


def ask_category(guess, confidence, known):
    while True:
        answer = input(
            f"Not sure (guess: {guess}, {confidence:.2f}). Category? "
        ).strip().title()
        if not answer:
            return guess                      # Enter accepts the guess
        if confirm_new(answer, known):
            return answer
        print(f"Known categories: {', '.join(sorted(known))}")


def main():
    args = build_parser().parse_args()
    conn = db.connect()
    try:
        if args.command == "add":
            known = known_categories(conn)
            m = model.train(model.SEED + db.labeled_examples(conn))
            guess, confidence = model.predict(m, args.description)

            if confidence >= model.THRESHOLD:
                category = guess
            else:
                category = ask_category(guess, confidence, known)

            db.addExpenses(conn, args.amount, args.description, category)
            print(f"Saved: {args.description} -> {category}")

        elif args.command == "list":
            for e in db.listExpenses(conn):
                print(f"{e['id']}  {e['date']}  {e['amount']}  "
                      f"{e['description']}  {e['category']}")

        elif args.command == "fix":
            new_cat = args.category.strip().title()
            if not confirm_new(new_cat, known_categories(conn)):
                print("Cancelled.")
            elif db.set_category(conn, args.id, new_cat):
                print(f"Expense {args.id} -> {new_cat}")
            else:
                print(f"No expense with id {args.id}")

        elif args.command == "summary":
            for r in db.category_totals(conn):
                print(f"{r['cat']:<15} {r['total']:>8.2f}")
    finally:
        conn.close()


if __name__ == "__main__":
    main()