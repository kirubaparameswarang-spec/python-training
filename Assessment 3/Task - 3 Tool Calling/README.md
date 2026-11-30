
# Task 3 - Tool Calling

## Overview
An AI-powered customer support assistant
using Groq function calling and SQLite.

## Features
- AI-powered tool selection
- Customer information retrieval
- Order status retrieval
- Multiple tool calls
- SQLite database integration
- Error handling for missing records

## Available Tools
1. get_customer(customer_id)
2. get_order_status(order_id)

## Technologies
- Python
- Groq API
- SQLite
- python-dotenv

## Setup

Install dependencies:

pip install -r requirements.txt

Configure the .env file:

GROQ_API_KEY=your_api_key
GROQ_MODEL=llama-3.3-70b-versatile

## Run

python src/main.py

## Run Tests

python -m unittest discover -s tests -v
