import os
import sqlite3

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

client = OpenAI(
    api_key=os.getenv("OPENAI_API_KEY")
)

MODEL = os.getenv("OPENAI_MODEL", "gpt-5.5")

app = FastAPI(title="AI Customer Support Agent")


def get_db():

    return sqlite3.connect("support.db")


def create_database():

    conn = get_db()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS customers (
            id INTEGER PRIMARY KEY,
            name TEXT,
            email TEXT,
            plan TEXT
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS tickets (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            customer_id INTEGER,
            issue TEXT,
            status TEXT
        )
    """)

    cursor.execute("""
        INSERT OR IGNORE INTO customers
        (id, name, email, plan)
        VALUES
        (1, 'Rahul', 'rahul@gmail.com', 'Premium')
    """)

    conn.commit()
    conn.close()


create_database()

class ChatRequest(BaseModel):

    customer_id: int
    message: str


class TicketRequest(BaseModel):

    customer_id: int
    issue: str

def get_customer(customer_id):

    conn = get_db()
    cursor = conn.cursor()

    cursor.execute(
        "SELECT * FROM customers WHERE id = ?",
        (customer_id,)
    )

    customer = cursor.fetchone()

    conn.close()

    return customer

@app.post("/chat")

def chat(request: ChatRequest):

    customer = get_customer(request.customer_id)

    if not customer:

        raise HTTPException(
            status_code=404,
            detail="Customer not found"
        )

    customer_info = f"""
    Customer Name: {customer[1]}
    Customer Email: {customer[2]}
    Customer Plan: {customer[3]}
    """

    instructions = """
    You are an AI customer support assistant.

    Rules:

    1. Be polite and professional.
    2. Give short and clear answers.
    3. Use the provided customer information.
    4. Never invent customer information.
    5. If information is unavailable,
       tell the customer.
    6. If the problem needs human support,
       suggest creating a support ticket.
    """

    response = client.responses.create(

        model=MODEL,

        instructions=instructions,

        input=f"""
        Customer Information:
        {customer_info}

        Customer Question:
        {request.message}
        """
    )

    return {
        "customer": customer[1],
        "question": request.message,
        "answer": response.output_text
    }


@app.post("/tickets")

def create_ticket(request: TicketRequest):

    customer = get_customer(request.customer_id)

    if not customer:

        raise HTTPException(
            status_code=404,
            detail="Customer not found"
        )

    conn = get_db()
    cursor = conn.cursor()

    cursor.execute(
        """
        INSERT INTO tickets
        (customer_id, issue, status)
        VALUES (?, ?, ?)
        """,
        (
            request.customer_id,
            request.issue,
            "Open"
        )
    )

    ticket_id = cursor.lastrowid

    conn.commit()
    conn.close()

    return {
        "message": "Support ticket created successfully",
        "ticket_id": ticket_id,
        "status": "Open"
    }


@app.get("/tickets/{customer_id}")

def get_tickets(customer_id: int):

    conn = get_db()
    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT * FROM tickets
        WHERE customer_id = ?
        """,
        (customer_id,)
    )

    tickets = cursor.fetchall()

    conn.close()

    return {
        "customer_id": customer_id,
        "tickets": tickets
    }


@app.get("/")

def home():

    return {
        "message": "AI Customer Support Agent is running"
    }