import streamlit as st
import pandas as pd
import random
import datetime
import os
import matplotlib.pyplot as plt
import seaborn as sns

FILE_NAME = "sales_data.csv"

# 10 Items as requested with realistic Indian Currency Prices (INR)
MENU = {
    "1. Burger": 150,
    "2. Pizza": 300,
    "3. Subway": 200,
    "4. Cold Beverages (Coke/Pepsi/Dew)": 60,
    "5. Hot Beverages (Coffee/Hot Choco)": 100,
    "6. Fries": 120,
    "7. Pasta (White/Red/Mix Sauce)": 250,
    "8. Garlic Bread": 140,
    "9. Desserts (Cheesecake/Pastries)": 180,
    "10. Add-ons (Sauce/Chilli Flakes/Oregano)": 20
}

PAYMENT_MODES = ["Cash", "Debit Card", "Credit Card", "UPI"]

def initialize_data():
    if not os.path.exists(FILE_NAME):
        df = pd.DataFrame(columns=[
            "Date", "Customer ID", "Customer Name", "Items Purchased", 
            "Total Amount", "Payment Mode"
        ])
        df.to_csv(FILE_NAME, index=False)

def main():
    st.set_page_config(page_title="Restaurant Billing Management", layout="wide", page_icon="🍽️")
    initialize_data()
    
    st.sidebar.title("🍽️ Navigation")
    choice = st.sidebar.radio("Go to:", ["Billing System", "Sales Dashboard"])
    
    if choice == "Billing System":
        st.title("🍔 Restaurant Billing Management System")
        st.markdown("Enter customer details and select items to generate a bill.")
        
        with st.form("billing_form"):
            col1, col2 = st.columns(2)
            with col1:
                customer_name = st.text_input("Customer Name", placeholder="Enter full name")
            with col2:
                payment_mode = st.selectbox("Mode of Payment", PAYMENT_MODES)
                
            st.markdown("### Select Items")
            
            selected_items = {}
            # Display items in a grid layout (3 columns)
            cols = st.columns(3)
            for i, (item, price) in enumerate(MENU.items()):
                with cols[i % 3]:
                    qty = st.number_input(f"{item} (₹{price})", min_value=0, step=1, key=f"qty_{item}")
                    if qty > 0:
                        selected_items[item] = qty
            
            submit_button = st.form_submit_button("Generate Bill & Save")
            
            if submit_button:
                if not customer_name.strip():
                    st.error("❌ Please enter the Customer Name.")
                elif not selected_items:
                    st.error("❌ Please select at least one item to generate a bill.")
                else:
                    customer_id = f"CUST-{random.randint(10000, 99999)}"
                    total_amount = sum(MENU[item] * qty for item, qty in selected_items.items())
                    
                    items_str = ", ".join([f"{item.split('.')[1].strip()} x{qty}" for item, qty in selected_items.items()])
                    
                    new_entry = {
                        "Date": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                        "Customer ID": customer_id,
                        "Customer Name": customer_name,
                        "Items Purchased": items_str,
                        "Total Amount": total_amount,
                        "Payment Mode": payment_mode
                    }
                    
                    # Save to CSV
                    df = pd.read_csv(FILE_NAME)
                    df = pd.concat([df, pd.DataFrame([new_entry])], ignore_index=True)
                    df.to_csv(FILE_NAME, index=False)
                    
                    st.success(f"✅ Bill Generated Successfully for **{customer_name}**!")
                    st.info(f"🆔 **Customer ID:** {customer_id}")
                    st.metric(label="Total Purchase Amount", value=f"₹{total_amount}")
                    
        # Feature: Export Data to CSV
        st.markdown("---")
        st.subheader("📥 Export Data")
        if os.path.exists(FILE_NAME):
            with open(FILE_NAME, "rb") as file:
                st.download_button(
                    label="Download All Sales Data to CSV/Excel",
                    data=file,
                    file_name="restaurant_sales_data.csv",
                    mime="text/csv"
                )
                
    elif choice == "Sales Dashboard":
        st.title("📈 Sales Data & Analytics Dashboard")
        
        if not os.path.exists(FILE_NAME):
            st.warning("No sales data available yet. Please generate some bills.")
            return
            
        df = pd.read_csv(FILE_NAME)
        
        if df.empty:
            st.warning("No sales data available yet. Please generate some bills.")
        else:
            # Key Metrics
            total_sales = df["Total Amount"].sum()
            total_orders = len(df)
            avg_order_value = total_sales / total_orders if total_orders > 0 else 0
            
            st.markdown("### 📊 Key Metrics")
            col1, col2, col3 = st.columns(3)
            col1.metric("Total Revenue (INR)", f"₹{total_sales:,.2f}")
            col2.metric("Total Orders", total_orders)
            col3.metric("Average Order Value", f"₹{avg_order_value:,.2f}")
            
            st.markdown("---")
            
            # Matplotlib & Seaborn Charts
            st.markdown("### 📈 Visual Reports")
            col_chart1, col_chart2 = st.columns(2)
            
            with col_chart1:
                st.subheader("Orders by Payment Mode")
                fig1, ax1 = plt.subplots(figsize=(6, 4))
                payment_counts = df["Payment Mode"].value_counts()
                sns.barplot(x=payment_counts.index, y=payment_counts.values, ax=ax1, palette="mako")
                ax1.set_ylabel("Number of Orders")
                ax1.set_xlabel("Payment Mode")
                plt.xticks(rotation=45)
                st.pyplot(fig1)
                
            with col_chart2:
                st.subheader("Revenue Share by Payment Mode")
                fig2, ax2 = plt.subplots(figsize=(6, 4))
                rev_by_payment = df.groupby("Payment Mode")["Total Amount"].sum()
                
                # Plot Pie Chart
                explode = tuple([0.05] * len(rev_by_payment))
                ax2.pie(rev_by_payment, labels=rev_by_payment.index, autopct='%1.1f%%', 
                        startangle=140, colors=sns.color_palette("pastel"), explode=explode)
                ax2.axis('equal')
                st.pyplot(fig2)
                
            st.markdown("---")
            st.subheader("📋 Recent Transactions (Raw Data)")
            st.dataframe(df.sort_values(by="Date", ascending=False).head(15), use_container_width=True)

if __name__ == "__main__":
    main()
