import streamlit as st
from engine import NG

# Streamlit Page Configuration
st.set_page_config(page_title="Fast Food Bot", page_icon="🍔")

# Initialize Session State
if "engine" not in st.session_state:
    st.session_state.engine = NG()

if "messages" not in st.session_state:
    st.session_state.messages = [
        {"role": "assistant", "content": "Welcome to the Fast Food Bot! 🍔🍟 What can I get for you today? (Ask for 'menu' if you're not sure!)"}
    ]

if "cart" not in st.session_state:
    st.session_state.cart = {} # { item_key: qty }

# Sidebar - Cart display
with st.sidebar:
    st.title("🛒 Your Cart")
    
    total_price = 0
    if not st.session_state.cart:
        st.write("Your cart is empty.")
    else:
        for item, qty in st.session_state.cart.items():
            menu_info = st.session_state.engine.menu_data[item]
            price = menu_info['price'] * qty
            total_price += price
            st.write(f"{menu_info['emoji']} {qty}x {item.title()} - ${price}")
        
        st.divider()
        st.subheader(f"Total: ${total_price}")

# Main Chat Interface
st.title("🍔 Fast Food Bot")

# Render previous messages
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# Handle new user input
if prompt := st.chat_input("Enter your order or ask for the menu..."):
    # Add user message
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    # Process intent
    engine = st.session_state.engine
    intent = engine.detect_intent(prompt)
    
    response = ""
    
    if intent == "ASK MENU":
        menu_lines = ["Here is our menu:"]
        for k, v in engine.menu_data.items():
            menu_lines.append(f"- {v['emoji']} **{k.title()}** (${v['price']}): {v['desc']}")
        response = "\n".join(menu_lines)
        
    elif intent == "UNKNOWN":
        # Assume user is ordering something
        orders = engine._parse_orders(prompt)
        if orders:
            added = []
            for order in orders:
                item = order['item']
                qty = order['qty']
                # Add to cart
                st.session_state.cart[item] = st.session_state.cart.get(item, 0) + qty
                added.append(f"{qty}x {item}")
            
            response = f"Got it! I added {', '.join(added)} to your cart. Anything else?"
        else:
            response = "I'm sorry, I didn't quite catch that. You can ask to see the 'menu' or try rephrasing your order."

    elif intent == "CHECKOUT":
        if not st.session_state.cart:
            response = "Your cart is empty! Order something before checking out."
        else:
            # We need to compute total here since the sidebar's total_price might be stale if we don't rerun
            checkout_total = 0
            response = "Here is your final bill:\n\n"
            for item, qty in st.session_state.cart.items():
                price = engine.menu_data[item]['price'] * qty
                checkout_total += price
                response += f"- {qty}x {item.title()}: ${price}\n"
            response += f"\n**Total: ${checkout_total}**\n\nThanks for your order! Your food will be ready soon."
            # Clear cart after checkout
            st.session_state.cart = {}

    elif intent == "CANCEL_ALL":
        st.session_state.cart = {}
        response = "Alright, I've emptied your cart."

    elif intent == "REDUCE_ITEM":
        # Try to parse what they want to remove
        orders = engine._parse_orders(prompt)
        if orders:
            removed = []
            for order in orders:
                item = order['item']
                qty = order['qty']
                if item in st.session_state.cart:
                    st.session_state.cart[item] -= qty
                    if st.session_state.cart[item] <= 0:
                        del st.session_state.cart[item]
                    removed.append(f"{qty}x {item}")
            if removed:
                response = f"Removed {', '.join(removed)} from your cart."
            else:
                response = "You don't have that in your cart."
        else:
            response = "What would you like to cancel? E.g., 'cancel 1 burger'"

    elif intent == "RESET":
        st.session_state.cart = {}
        st.session_state.messages = [
            {"role": "assistant", "content": "I've reset everything. Let's start over! What can I get for you?"}
        ]
        if hasattr(st, "rerun"):
            st.rerun()
        else:
            st.experimental_rerun()

    elif intent == "NO":
        response = "Okay. Let me know what else you'd like to do."
    
    # Save and display assistant response
    if intent != "RESET":
        st.session_state.messages.append({"role": "assistant", "content": response})
        with st.chat_message("assistant"):
            st.markdown(response)
        
        # Rerun to update sidebar
        if hasattr(st, "rerun"):
            st.rerun()
        else:
            st.experimental_rerun()
