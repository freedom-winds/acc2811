# Class Fund Management System API Documentation

## Basic Information
- Base Path: `/api/v1`
- Authentication Method: Based on Cookie/Session and JWT (Token in request header)
- Universal Response Format:
	```json
  {
    "code": 200, 
    "msg": "success",
    "data": {} 
  }
	```

## 1. Authentication Module (Auth)

### 1.1 User Login

- **POST** `/auth/login`
    
- **Parameters**: `username`, `password`
    
- **Returns**: User information (including `role`, `force_reset_pwd` flag)
    

### 1.2 Change Password

- **POST** `/auth/change-password`
    
- **Description**: Forced password change or regular password change.
    
- **Parameters**: `old_password`, `new_password`
    

### 1.3 Get Current User Information

- **GET** `/auth/me`
    

### 1.4 Logout

- **POST** `/auth/logout`
    

## 2. User Management (Super Exclusive)

### 2.1 Get User List

- **GET** `/users`
    
- **Returns**: `[{ id, username, role, pwd_changed }]`
    

### 2.2 Modify User Level

- **PUT** `/users/<id>/role`
    
- **Parameters**: `role` (admin/user)
    

## 3. Core Business Module (Fund)

### 3.1 Get Class Fund Overview and Public Board List (with Pagination)

- **GET** `/funds/board`
    
- **Parameters**: `page` (default 1), `size` (default 20)
    
- **Description**: Returns total balance calculation (total income - reimbursed expenses), and income/expense list in reverse chronological order (excluding rejected expenses).
    
- **Returns**    
- ```
    {
      "total_balance": 1500.50,
      "list": [
        {
          "id": 1,
          "type": "expense", // collect, income, expense
          "status": 1, // 0-pending, 1-reimbursed, 2-rejected
          "amount": 200,
          "date": "2026-02-28",
          ...
        }
      ],
      "total_pages": 5
    }
    ```
    
### 3.1.1 Get Full Income/Expense Records (Super, with Pagination)

- **GET** `/funds/records`
    
- **Parameters**: `page` (default 1), `size` (default 20)
    
- **Description**: Returns all records including rejected expense items, sorted by date descending, for super-admin full-table management.
    
- **Returns**
- ```
    {
      "list": [
        {
          "id": 7,
          "type": "expense",
          "status": 2,
          "amount": 88.5,
          "date": "2026-03-01",
          "proofs": ["/uploads/xxx.jpg"]
        }
      ],
      "total_pages": 3
    }
    ```
    

### 3.2 Submit/Create Expense Reimbursement (Admin/Super)

- **POST** `/funds/expense`
    
- **Content-Type**: `multipart/form-data`
    
- **Parameters**: `date`, `payer` (optional), `content`, `remark` (optional), `proofs` (file array 1-9 images)
    

### 3.3 Modify Expense Reimbursement (Super)

- **PUT** `/funds/expense/<id>`
    
- **Content-Type**: `multipart/form-data`
    
- **Parameters**: Supports modifying all text fields, supports passing in retained old image list and newly uploaded image files.
    

### 3.4 Review Expense Reimbursement (Super)

- **PATCH** `/funds/expense/<id>/status`
    
- **Parameters**: `status` (0-pending, 1-reimbursed, 2-rejected)
    
- **Description**: Set as reimbursed/rejected/withdraw all reuse this interface.
    

### 3.5 Create/Modify Income (Super)

- **POST / PUT** `/funds/income` / `/funds/income/<id>`
    
- **Parameters**: `amount`, `income_type` (online/offline)
    

### 3.6 Create/Modify Class Fee Collection (Super)

- **POST / PUT** `/funds/collect` / `/funds/collect/<id>`
    
- **Parameters**: `attendees`, `per_capita`, `online_amount`, `offline_amount`
    
- **Logic Validation**: `online_amount + offline_amount == attendees * per_capita`
    

### 3.7 Delete Income/Expense Records (Super)

- **DELETE** `/funds/record/<type>/<id>`
    

## 4. Report Module (Super)

### 4.1 Export Report

- **GET** `/export/excel`
    
- **Parameters**: `start_date`, `end_date`
    
- **Returns**: Excel file stream
