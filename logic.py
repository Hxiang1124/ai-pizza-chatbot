from flask import session
from db import save_order
from gemini_service import understand_order


menu = {
    1: {
        "key": "aloha_chicken",
        "name": "aloha chicken",
        "price": 25
    },
    2: {
        "key": "beef_pepperoni",
        "name": "beef pepperoni",
        "price": 15
    },
    3: {
        "key": "chicken_delight",
        "name": "chicken delight",
        "price": 25
    },
    4: {
        "key": "chicken_sensation",
        "name": "chicken sensation",
        "price": 25
    },
    5: {
        "key": "chicken_pepperoni",
        "name": "chicken pepperoni",
        "price": 25
    },
    6: {
        "key": "deluxe_cheese",
        "name": "deluxe cheese",
        "price": 10
    },
    7: {
        "key": "hawaiian_chicken",
        "name": "hawaiian chicken",
        "price": 25
    },
    8: {
        "key": "island_tuna",
        "name": "island tuna",
        "price": 20
    },
    9: {
        "key": "veggie_lover",
        "name": "veggie lover",
        "price": 15
    }
}


def find_matches(user_input):

    user_input = user_input.lower()
    matches = []

    for pizza_id, item in menu.items():

        if user_input in item["name"]:
            matches.append(pizza_id)

    return matches


def handle_message(user_input):

    user_input = user_input.strip()
    command = user_input.lower()

    if "state" not in session:

        session["state"] = "ASK_NAME"

        session["order"] = {
            "items": []
        }

    if command == "cancel":

        session.clear()
        return "Bot: Order cancelled."

    if command == "restart":

        session.clear()

        session["state"] = "ASK_NAME"

        session["order"] = {
            "items": []
        }

        return "Bot: Restarted. What is your name?"

    state = session["state"]
    order = session["order"]

    # =========================
    # ASK NAME
    # =========================

    if state == "ASK_NAME":

        order["name"] = user_input

        session["state"] = "ASK_PIZZA"
        session["order"] = order
        session.modified = True

        return "Bot: What pizza do you want?"

    # =========================
    # ASK PIZZA
    # =========================

    elif state == "ASK_PIZZA":

        # =========================
        # GEMINI AI UNDERSTANDING
        # =========================

        ai_result = understand_order(user_input)

        if ai_result:

            pizza_name = ai_result.get("pizza")

            try:
                quantity = int(ai_result.get("quantity", 1))
            except:
                quantity = 1

            if pizza_name:

                for pizza_id, item in menu.items():

                    if item["name"] == pizza_name:

                        for _ in range(quantity):

                            order["items"].append({
                                "id": pizza_id,
                                "name": item["name"],
                                "price": item["price"]
                            })

                        session["order"] = order
                        session["state"] = "ASK_ADD_MORE"
                        session.modified = True

                        return (
                            f"Bot: Added {quantity} "
                            f"{item['name'].title()} pizza(s).\n"
                            f"Would you like to add another pizza? (yes/no)"
                        )

        # =========================
        # FALLBACK NORMAL MATCHING
        # =========================

        matches = find_matches(command)

        if len(matches) == 0:

            return "Bot: Sorry, we don't have that pizza."

        elif len(matches) == 1:

            pizza_id = matches[0]

            order["items"].append({
                "id": pizza_id,
                "name": menu[pizza_id]["name"],
                "price": menu[pizza_id]["price"]
            })

            session["order"] = order
            session["state"] = "ASK_ADD_MORE"
            session.modified = True

            return "Bot: Would you like to add another pizza? (yes/no)"

        else:

            session["matches"] = matches
            session["state"] = "ASK_PIZZA_CHOICE"
            session.modified = True

            response = "Bot: I found multiple options:\n"

            for i, pizza_id in enumerate(matches, 1):

                response += f"{i}. {menu[pizza_id]['name']}\n"

            response += "Please choose one (number or full name)."

            return response

    # =========================
    # ASK PIZZA CHOICE
    # =========================

    elif state == "ASK_PIZZA_CHOICE":

        matches = session.get("matches", [])

        if command.isdigit():

            index = int(command) - 1

            if 0 <= index < len(matches):

                pizza_id = matches[index]

            else:

                return "Bot: Invalid choice."

        else:

            pizza_id = None

            for m in matches:

                if command in menu[m]["name"]:

                    pizza_id = m
                    break

            if pizza_id is None:

                return "Bot: Please choose a valid option."

        order["items"].append({
            "id": pizza_id,
            "name": menu[pizza_id]["name"],
            "price": menu[pizza_id]["price"]
        })

        session["order"] = order
        session["state"] = "ASK_ADD_MORE"
        session.modified = True

        return "Bot: Would you like to add another pizza? (yes/no)"

    # =========================
    # ASK ADD MORE
    # =========================

    elif state == "ASK_ADD_MORE":

        if command == "yes":

            session["state"] = "ASK_PIZZA"
            session["order"] = order
            session.modified = True

            return "Bot: What pizza would you like to add?"

        elif command == "no":

            session["state"] = "ASK_TAKEAWAY"
            session["order"] = order
            session.modified = True

            return "Bot: Take away? (yes/no)"

        else:

            return "Bot: Please reply with yes or no."

    # =========================
    # ASK TAKEAWAY
    # =========================

    elif state == "ASK_TAKEAWAY":

        if command not in ["yes", "no"]:

            return "Bot: Please reply with yes or no."

        takeaway_bool = True if command == "yes" else False

        order["takeaway"] = takeaway_bool

        session["order"] = order
        session["state"] = "ASK_CONFIRM"
        session.modified = True

        takeaway_text = "Yes" if takeaway_bool else "No"

        items_text = ""
        total = 0

        for item in order["items"]:

            items_text += (
                f"- {item['name'].title()} "
                f"(${item['price']})\n"
            )

            total += item["price"]

        return (
            f"Bot: Your order:\n"
            f"Name: {order['name']}\n"
            f"Pizza:\n{items_text}\n"
            f"Take away: {takeaway_text}\n"
            f"Total: ${total}\n"
            f"Confirm? (yes/no)"
        )

    # =========================
    # ASK CONFIRM
    # =========================

    elif state == "ASK_CONFIRM":

        if command == "yes":

            pizza_summary = ", ".join([
                item["name"] for item in order["items"]
            ])

            total_price = sum([
                item["price"] for item in order["items"]
            ])

            save_order(
                order["name"],
                pizza_summary,
                order["takeaway"],
                total_price
            )

            session.clear()

            return "Bot: Order confirmed and saved!"

        elif command == "no":

            session.clear()

            return "Bot: Order cancelled. Start again with your name."

        else:

            return "Bot: Please reply with yes or no."

    return "Bot: Something went wrong."