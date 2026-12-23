
# ⚖️ Clause Sense

### Explainable AI for Legal Document Intelligence, Risk Clause Detection and Regulatory Compliance Checking

![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white)
![React](https://img.shields.io/badge/React-20232A?style=for-the-badge&logo=react)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?style=for-the-badge&logo=fastapi&logoColor=white)
![PyTorch](https://img.shields.io/badge/PyTorch-EE4C2C?style=for-the-badge&logo=pytorch&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-316192?style=for-the-badge&logo=postgresql&logoColor=white)

## 📌 Project Overview

Clause Sense is an AI-powered legal document intelligence framework designed to simplify contract analysis, identify potentially risky clauses, examine contractual relationships and assist with regulatory compliance checking.

The project combines Natural Language Processing (NLP), Explainable Artificial Intelligence (XAI), semantic search and graph-based reasoning to make legal documents easier to understand and review.

Unlike conventional keyword-based systems, Clause Sense aims to understand the contextual meaning of contractual provisions and provide evidence-grounded explanations for its findings.

## 🎯 Objectives

- Automate legal document analysis.
- Extract and classify contractual clauses.
- Identify potentially risky contractual provisions.
- Analyze dependencies between related clauses.
- Retrieve relevant contractual and regulatory evidence.
- Assist with regulatory compliance checking.
- Provide transparent and understandable explanations.
- Reduce manual document review effort.

## 🚀 Core Features

The following features represent the intended project scope.

| Feature | Description |
|---|---|
| Document Analysis | Extract and process PDF and DOCX documents |
| Clause Classification | Identify different contractual clause categories |
| Risk Detection | Categorize clauses into Low, Medium and High risk |
| Semantic Search | Retrieve contextually relevant information |
| Cross-Clause Analysis | Identify dependencies and potential inconsistencies |
| Compliance Checking | Evaluate clauses against predefined regulatory rules |
| Explainable AI | Provide evidence-grounded explanations |
| Report Generation | Generate structured Risk and Compliance Reports |

## 🧠 System Architecture

```mermaid
flowchart TD
    A[Document Upload] --> B[Text Extraction]
    B --> C[Text Preprocessing]
    C --> D[Clause Segmentation]
    D --> E[LegalBERT / InLegalBERT]
    E --> F[Clause Classification]
    F --> G[Risk Detection]
    G --> H[Semantic Evidence Retrieval]
    H --> I[Cross-Clause Analysis]
    I --> J[Regulatory Compliance Checking]
    J --> K[Explainable Results]
    K --> L[Risk and Compliance Report]
```

## 🛠️ Proposed Technology Stack

| Category | Technology |
|---|---|
| Programming Language | Python |
| Frontend | React |
| Backend | FastAPI |
| Artificial Intelligence | LegalBERT, InLegalBERT |
| Deep Learning | PyTorch |
| NLP | Hugging Face Transformers |
| Vector Search | FAISS / ChromaDB |
| Database | PostgreSQL |
| Deployment | Docker |
| Version Control | Git and GitHub |

## 📊 Datasets

The following public datasets are selected for model development and evaluation:

- **CUAD** — Contract Understanding Atticus Dataset.
- **ContractNLI** — Contractual inference and evidence identification.
- **LEDGAR** — Legal provision classification.

Additional risk annotations are required to evaluate Low, Medium and High-risk classifications.

## ⚖️ Regulatory Knowledge Base

The proposed compliance module uses selected rules derived from:

- General Data Protection Regulation (GDPR).
- Digital Personal Data Protection Act, 2023.
- Indian Contract Act, 1872.

Compliance findings are limited to the rules included in the knowledge base.

## 📈 Performance Metrics

| Evaluation Objective | Metrics |
|---|---|
| Clause Classification | Precision, Recall, F1-score, Macro-F1 |
| Risk Detection | Precision, Recall, F1-score |
| Evidence Retrieval | Precision@k, Recall@k |
| Explanation Quality | Evidence Relevance, Human Assessment |
| Processing Efficiency | Average Analysis Time per Document |

Special emphasis is placed on high-risk recall to reduce the possibility of overlooking critical contractual provisions.

The proposed system will also be compared against a keyword-based baseline.

Experimental results will be updated following implementation and evaluation.

## 🔬 Research Foundation

The project draws inspiration from the following research:

1. COMPACT: Building Compliance Paralegals via Clause Graph Reasoning over Contracts.
2. Better Call CLAUSE: A Discrepancy Benchmark for Auditing LLMs' Legal Reasoning Capabilities.
3. LEGAL-BERT: The Muppets Straight Out of Law School.
4. ContractNLI: A Dataset for Document-level Natural Language Inference for Contracts.
5. LexGLUE: A Benchmark Dataset for Legal Language Understanding in English.
6. CUAD: An Expert-Annotated NLP Dataset for Legal Contract Review.
7. LEDGAR: A Large-Scale Multi-label Corpus for Text Classification of Legal Provisions in Contracts.

## 💻 Getting Started

Clone the repository:

```bash
git clone https://github.com/vedhavihith/Clause-Sense.git
cd Clause-Sense
```

Refer to the frontend and backend configuration files for dependency installation, environment variables and application startup instructions.

## 🌍 Potential Applications

- Legal contract review.
- Enterprise document management.
- Business agreement analysis.
- Regulatory compliance assistance.
- Vendor agreement screening.
- Contractual risk assessment.
- Legal AI research.

## 🔮 Future Enhancements

- Retrieval-Augmented Generation (RAG).
- Interactive document-based question answering.
- Automatic document summarization.
- Deadline and expiry date extraction.
- Intelligent reminders and notifications.
- Multilingual document support.
- OCR-based scanned document processing.
- Jurisdiction-aware compliance analysis.
- Reviewer feedback and continuous improvement.

## 👥 Project Team

| Name | Role |
|---|---|
| Areddy Vedhavihith Reddy | Project Team Member |
| Munipala Meghana | Project Team Member |
| K. S. Nissy Nerolika | Project Team Member |

### Project Guide

Mrs. D. Madhavi — Assistant Professor

### Institution

CMR College of Engineering & Technology

Department of Computer Science and Engineering (Artificial Intelligence and Machine Learning)

Academic Year: 2026–2027

## 📌 Project Status

Under development — B.Tech Final Year Major Project.

## ⚠️ Disclaimer

Clause Sense is designed as an AI-assisted decision-support system for preliminary document review. It does not provide professional legal advice or guarantee regulatory compliance.

Users should consult qualified legal professionals before making legal decisions.

## 🤝 Contributions

Suggestions, feedback and research collaboration are welcome.

## ⭐ Support

If you find this project interesting, consider giving the repository a star.

---

**Clause Sense — Making legal documents easier to understand, analyze and verify.**
