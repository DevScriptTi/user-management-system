import streamlit as st
from pymongo import MongoClient
from bson import ObjectId
import pandas as pd

# ---------------------------
# MongoDB Connection
# ---------------------------
client = MongoClient("mongodb://localhost:27017/")
db = client["user_management"]
collection = db["users"]

st.title("User Management System")

# ---------------------------
# Helper Functions
# ---------------------------
def get_users():
    return list(collection.find())

def add_user(user):
    if collection.find_one({"phone": user["phone"]}):
        return False, "Phone number already exists!"
    collection.insert_one(user)
    return True, "User added successfully!"

def update_user(user_id, updated_data):
    collection.update_one({"_id": ObjectId(user_id)}, {"$set": updated_data})

def delete_user(user_id):
    collection.delete_one({"_id": ObjectId(user_id)})

def get_user_by_id(user_id):
    return collection.find_one({"_id": ObjectId(user_id)})

# ---------------------------
# Add User Form
# ---------------------------
st.subheader(" Add User")

with st.form("add_form"):
    first_name = st.text_input("First Name")
    last_name = st.text_input("Last Name")
    birth_date = st.date_input("Birth Date")
    birth_place = st.text_input("Birth Place")
    phone = st.text_input("Phone Number")

    submitted = st.form_submit_button("Add User")

    if submitted:
        if not all([first_name, last_name, birth_place, phone]):
            st.error("All fields are required!")
        else:
            user = {
                "first_name": first_name,
                "last_name": last_name,
                "birth_date": str(birth_date),
                "birth_place": birth_place,
                "phone": phone
            }
            success, msg = add_user(user)
            if success:
                st.success(msg)
            else:
                st.error(msg)

# ---------------------------
# Display Users
# ---------------------------
st.subheader(" Users List")

users = get_users()

if users:
    df = pd.DataFrame(users)
    df["_id"] = df["_id"].astype(str)

    st.dataframe(df)

    selected_id = st.selectbox("Select User ID", df["_id"])

    col1, col2 = st.columns(2)

    # DELETE
    with col1:
        if st.button("🗑️ Delete User"):
            delete_user(selected_id)
            st.success("User deleted!")

    # LOAD FOR UPDATE
    with col2:
        if st.button("✏️ Load for Update"):
            selected_user = get_user_by_id(selected_id)
            if selected_user:
                st.session_state["update_user"] = selected_user
            else:
                st.error("User not found!")

# ---------------------------
# Update Section
# ---------------------------
if "update_user" in st.session_state:
    st.subheader("✏️ Update User")

    user = st.session_state["update_user"]

    if user:
        with st.form("update_form"):
            first_name = st.text_input("First Name", user.get("first_name", ""))
            last_name = st.text_input("Last Name", user.get("last_name", ""))
            birth_place = st.text_input("Birth Place", user.get("birth_place", ""))
            phone = st.text_input("Phone Number", user.get("phone", ""))

            update_submit = st.form_submit_button("Update")

            if update_submit:
                if not all([first_name, last_name, birth_place, phone]):
                    st.error("All fields are required!")
                else:
                    updated_data = {
                        "first_name": first_name,
                        "last_name": last_name,
                        "birth_place": birth_place,
                        "phone": phone
                    }
                    update_user(user["_id"], updated_data)
                    st.success("User updated successfully!")
                    del st.session_state["update_user"]
    else:
        st.error("User not found!")