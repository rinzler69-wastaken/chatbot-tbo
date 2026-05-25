import re

# Engine Object
class NG():

    # Init Engine Attribs
    def __init__(self):
        # Menu Arrays
        self.menu_data = {
            'burger' : {'price' : 15, 'desc' : 'Classic beef patty with cheese and lettuce', 'emoji': '🍔'},
            'fries' : {'price' : 10, 'desc' : 'Crispy golden shoestring fries', 'emoji': '🍟'},
            'milkshake' : {'price' : 10, 'desc' : 'Thick and creamy vanilla milkshake', 'emoji': '🥤'},
            'nuggets' : {'price' : 12, 'desc' : 'Crispy chicken nuggets with dipping sauce', 'emoji': '🍗'},
        }

        # Regex Patterns
        self.re_number = r"\b(\d+)\b"
        #Create Dynamic Regex Patterns from menu keys
        menu_keys = "|".join(self.menu_data.keys())
        self.re_menu = rf"\b({menu_keys})\b"
        self.re_split = r"[,.]|\band\b|\b&\b" # Sentence separators  (commas, periods, 'and', '&')

        # Regex for cancel/subtraction
        self.re_cancel_all = r"\b(cancel all|delete all|empty cart|empty all)\b"
        self.re_reduce = r"\b(cancel|subtract|not ordering|delete|remove)\b"

    # Single Segments Parser
    def _parse_single_segment(self, text):
        # Helper for processing pieces of sentences (e.g '2 burgers')
        text = text.lower().strip()

        # 1. Find items
        item_match = re.search(self.re_menu, text)
        if not item_match:
            return None

        item_key = item_match.group(1)
    
        # 2. Find Item Count (Default is 1)
        qty_match = re.search(self.re_number, text)
        qty = int(qty_match.group(1)) if qty_match else 1

        return {
            "item": item_key,
            "qty": qty,
            "price": self.menu_data[item_key]['price'],
            "emoji": self.menu_data[item_key]['emoji']
        }

    # Orders Parser
    def _parse_orders(self, full_text):
        # Parses compound sentences: "2 Milkshakes, 2 Burgers" into orders list.

        segments = re.split(self.re_split, full_text)

        found_orders = []
        for segment in segments:
            if segment.strip():
                order = self._parse_single_segment(segment)
                if order:
                    found_orders.append(order)

        return found_orders


    # Detect Intent
    def detect_intent(self, text):
        text = text.lower()
        if re.search(r"\b(reset|repeat|cancel all)\b", text):
            return "RESET"
        if re.search(self.re_cancel_all, text):
            return "CANCEL_ALL"
        if re.search(self.re_reduce, text):
            return "REDUCE_ITEM"
        if re.search(r"(menu|what is available|what do you have|what is in stock|list)", text):
            return "ASK MENU"
        if re.search(r"\b(finish|complete|pay|checkout|enough|sufficient|all set)\b", text):
            return "CHECKOUT"
        if re.search(r"\b(no|nope|cancel|nein|wrong)\b", text):
            return "NO"
        return "UNKNOWN"

    # Print final menu
    def print_menu(self):
        print(self.menu_data)



