# Inventory Management System (Python / Tkinter / SQLite)

A desktop inventory management application built with **Python**, **Tkinter**, and **SQLite**, featuring role-based access control (RBAC), multi-criteria filtering, and full CRUD operations for products and warehouses.

## Features
- **Authentication & Role-Based Access Control (RBAC):** Supports distinct roles (`ADMIN`, `PRODUCTOS`, `ALMACENES`, and read-only users) to restrict write/delete operations in the UI.
- **Last Login Tracking:** Automatically logs the timestamp of each user's most recent login.
- **Dynamic Product Filtering:** Filter inventory by name, department, warehouse, price range, and stock quantity using parameterized SQL queries (preventing SQL injection).
- **Relational Data (CRUD):** Manage products and warehouses linked via foreign keys, displayed using SQL `LEFT JOIN` queries.

## Tech Stack
- **Language:** Python 3
- **GUI:** Tkinter / ttk
- **Database:** SQLite3
- **Imaging:** Pillow (`PIL`)

## Installation & Usage

1. **Clone the repository**
   ```bash
   git clone [https://github.com/jeesqr/](https://github.com/jeesqr/)<nombre-de-tu-repo>.git
   cd <nombre-de-tu-repo>
