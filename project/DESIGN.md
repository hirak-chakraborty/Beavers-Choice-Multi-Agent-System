# Beaver's Choice AI-Assisted Sales System

## Design Document

Author: Hirak Jyoti Chakraborty

Date: July 2026

# 1. Project Overview

The Beaver's Choice Multi-Agent Sales System is an AI-assisted sales processing application designed to automate the workflow of handling customer quote requests for a paper supply company. The system accepts customer requests written in natural language, extracts the required order details using a Large Language Model (LLM), verifies inventory availability, calculates pricing and discounts, records successful sales transactions, and updates the company's financial records.

The solution combines AI-driven request understanding with deterministic business logic. The LLM is responsible only for interpreting unstructured customer requests and converting them into structured data, while all inventory validation, pricing, supplier delivery estimation, and transaction processing are handled through application logic and database operations. This separation improves reliability, transparency, and maintainability.

The system uses a SQLite database to manage inventory, transaction history, and financial information. By integrating AI with traditional business services, the application demonstrates how intelligent automation can simplify sales operations while maintaining accurate inventory and financial records.

# 2. Project Objectives

The primary objectives of this project are:

- Accept customer quote requests written in natural language.
- Use an AI agent to convert unstructured customer requests into structured order information.
- Verify product availability using the company's inventory database.
- Calculate order pricing and quantity-based discounts automatically.
- Record successful sales transactions and update inventory and financial records.
- Provide estimated supplier delivery dates for items that cannot be fulfilled from current inventory.
- Demonstrate the integration of Large Language Models (LLMs) with traditional business logic and database-driven operations.

# 3. System Architecture

The system follows a layered architecture that combines an AI-powered request parser with deterministic business logic and database operations. The AI model is responsible only for understanding natural language customer requests, while all business decisions and financial operations are performed using application logic and predefined tools.

## High-Level Architecture

![System Architecture](../docs/system_architecture.png)

## Architectural Components

### AI Request Parser

The PydanticAI Request Parser Agent receives customer requests written in natural language and converts them into a structured `CustomerRequest` object. This component is responsible only for information extraction and does not perform inventory lookups or pricing decisions.

### Business Logic Layer

The business logic layer validates inventory availability, normalizes product names, calculates pricing and discounts, determines supplier delivery estimates when required, and records successful sales transactions.

### Database Layer

The SQLite database stores inventory information and transaction history. It is also used to generate financial reports by calculating the current cash balance and inventory value after each processed request.

# 4. AI Agent Design

The system uses a PydanticAI agent as the request parser. Its sole responsibility is to interpret customer requests written in natural language and convert them into a structured `CustomerRequest` object. The agent extracts information such as the requested products, quantities, request date, and delivery date while ensuring the output conforms to the predefined Pydantic schema.

Unlike traditional conversational AI systems, the agent does not perform inventory lookups, pricing calculations, or database operations. These tasks are intentionally delegated to deterministic business logic implemented within the application. This separation of responsibilities ensures that business rules remain predictable, testable, and independent of the LLM.

After the request is parsed, the structured data is processed by the application's business logic layer. This layer consists of dedicated functions responsible for inventory lookup, price calculation, discount calculation, supplier delivery estimation, and sales transaction processing. Separating AI-based language understanding from deterministic business logic improves reliability, maintainability, and testing.

# 5. Business Workflow

The following workflow describes how a customer request is processed from submission to completion.

```
Customer Request
        │
        ▼
AI Request Parser
(PydanticAI Agent)
        │
        ▼
Structured CustomerRequest
        │
        ▼
Normalize Product Names
        │
        ▼
Inventory Availability Check
        │
        ▼
Is Inventory Available?
        │
   ┌────┴────┐
   │         │
  Yes        No
   │         │
   ▼         ▼
Calculate   Supplier ETA
Quote
   │
   ▼
Record Sales Transaction
   │
   ▼
Update Database
   │
   ▼
Generate Financial Report
```

### Workflow Description

1. The customer submits a request in natural language.
2. The AI parser converts the request into a structured `CustomerRequest` object.
3. Product names are normalized to match inventory records.
4. Inventory availability is checked for each requested product.
5. If sufficient inventory exists, pricing and discounts are calculated.
6. The completed sale is recorded in the database.
7. Financial reports are updated to reflect the completed transaction.
8. If inventory is insufficient, the system provides an estimated supplier delivery date instead of completing the sale.

# 6. Database Design

The system uses a SQLite database to manage inventory data, transaction history, and financial reporting. The project uses a SQLite database for persistent data storage. SQLite provides a lightweight, serverless database solution that is well suited for managing inventory, transactions, and financial reporting within this application.

The database supports the following business operations:

- Store current inventory quantities for available products.
- Record completed sales transactions.
- Record stock orders when inventory is replenished.
- Generate financial reports by calculating current cash balance and inventory value.

## Database Usage

| Database Function | Purpose |
|-------------------|---------|
| Inventory Lookup | Retrieve current stock levels for requested products |
| Transaction Recording | Store completed sales transactions |
| Financial Reporting | Calculate cash balance and inventory value |
| Supplier Support | Estimate replenishment dates for unavailable inventory |

By separating persistent data storage from business logic, the system maintains consistent inventory records while allowing financial reports to reflect all completed transactions.

# 7. Design Decisions

Several design decisions were made to improve the reliability and maintainability of the system.

### AI for Language Understanding

The Large Language Model is used only for interpreting customer requests written in natural language. Restricting the AI component to information extraction reduces the possibility of incorrect business decisions while still providing the flexibility of natural language interaction.

### Deterministic Business Logic

Inventory validation, pricing, discount calculation, supplier delivery estimation, and transaction processing are implemented using deterministic Python functions. These operations follow predefined business rules and produce consistent, repeatable results.

### Separation of Responsibilities

The application separates AI-based request understanding from business operations. This modular architecture makes the system easier to maintain, test, and extend in the future.

### Database Consistency

All successful sales are recorded in the database before financial reports are generated. This ensures that inventory values and cash balances always reflect completed transactions.

# 8. Future Improvements

Although the current implementation satisfies the project requirements, several enhancements could further improve the system.

- Replace rule-based product normalization with semantic product matching using an LLM.
- Extend the system into a true multi-agent architecture by introducing specialized AI agents for inventory management, pricing, and sales processing coordinated through an orchestration agent.
- Recommend alternative products when requested items are unavailable.
- Integrate with external supplier APIs to obtain real-time inventory availability and delivery estimates.
- Replace SQLite with a production-grade relational database such as PostgreSQL for improved scalability.
- Develop a web-based user interface for customer interactions and sales management.

# 9. Conclusion

The Beaver's Choice Multi-Agent Sales System demonstrates how Large Language Models can be effectively integrated with traditional business applications. By combining AI-based natural language understanding with deterministic business logic and database-driven operations, the system automates customer request processing while maintaining accurate inventory and financial records.

The architecture emphasizes separation of responsibilities, allowing the AI component to focus on language understanding while business-critical operations remain transparent, predictable, and easy to maintain. This approach results in a reliable, extensible, and practical solution for AI-assisted sales automation.