``` mermaid
erDiagram
    Users ||--o{ Customers : "has profile"
    Users ||--o{ Notifications : "receives"
    Customers ||--o{ LoanApplications : "submits"
    LoanProducts ||--o{ LoanApplications : "is for"
    LoanApplications ||--o| Loans : "becomes"
    LoanApplications ||--o{ Documents : "requires"
    LoanApplications ||--o{ Collaterals : "has"
    Loans ||--o{ PaymentSchedules : "has"
    Loans ||--o{ Transactions : "has"

    Users {
        INT user_id PK
        VARCHAR username
        VARCHAR password_hash
        ENUM('customer', 'admin') role
        TIMESTAMP created_at
    }

    Customers {
        INT customer_id PK
        INT user_id FK
        VARCHAR full_name
        VARCHAR email
        VARCHAR phone
        TEXT address
        INT credit_score
        TIMESTAMP created_at
    }

    LoanProducts {
        INT product_id PK
        VARCHAR product_name
        TEXT description
        DECIMAL min_amount
        DECIMAL max_amount
        DECIMAL interest_rate_percent
        INT max_term_months
    }

    LoanApplications {
        INT application_id PK
        INT customer_id FK
        INT product_id FK
        DECIMAL requested_amount
        INT requested_term
        ENUM('pending', 'approved', 'rejected') status
        DATE application_date
        TEXT admin_notes
    }

    Documents {
        INT document_id PK
        INT application_id FK
        ENUM('id_proof', 'income_proof', 'address_proof') document_type
        VARCHAR file_path
        TIMESTAMP upload_date
    }

    Collaterals {
        INT collateral_id PK
        INT application_id FK
        VARCHAR asset_type
        DECIMAL estimated_value
        TEXT description
    }

    Loans {
        INT loan_id PK
        INT application_id FK
        DECIMAL disbursed_amount
        DECIMAL final_interest_rate
        INT term_months
        DATE start_date
        ENUM('active', 'paid_off', 'defaulted') status
    }

    PaymentSchedules {
        INT schedule_id PK
        INT loan_id FK
        DATE due_date
        DECIMAL amount_due
        DECIMAL principal_component
        DECIMAL interest_component
        ENUM('pending', 'paid') status
    }

    Transactions {
        INT transaction_id PK
        INT loan_id FK
        DATE transaction_date
        DECIMAL amount_paid
        ENUM('payment', 'fee', 'disbursement') type
        VARCHAR payment_method
    }

    Notifications {
        INT notification_id PK
        INT user_id FK
        TEXT message
        BOOLEAN is_read
        TIMESTAMP created_at
    }
```