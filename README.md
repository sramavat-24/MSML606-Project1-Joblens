# Job Search Application using BST and AVL Trees

This project is a Python-based job search application built on top of a real-world Kaggle job postings dataset. The goal of the project is to show how traditional tree-based data structures can still be useful when working with messy, large-scale real-world data.

The application allows users to search and browse job postings by title, company, location, and salary range. To support efficient salary-based queries, the project implements both a standard Binary Search Tree (BST) and an AVL Tree, and then benchmarks their performance to compare how balanced and unbalanced trees behave on real data.

---

## Project Overview

The dataset used in this project contains thousands of job postings with fields such as:

- Job title
- Company name
- Location
- Salary estimate
- Job description
- Rating
- Industry and sector information

Since the dataset comes from a real-world source, it includes several challenges such as:

- Missing salary values
- Inconsistent text formatting
- Company names mixed with ratings
- Blank or partial entries
- Mixed data types

To make the data usable, the project first performs preprocessing and cleaning, then builds searchable data structures on top of the cleaned dataset.

---

## Features

This application supports the following operations:

- Search jobs by title
- Filter jobs by company
- Filter jobs by location
- Query jobs within a salary range using a BST
- Query jobs within a salary range using an AVL Tree
- Compare BST and AVL Tree performance through benchmarking

---

## Why BST and AVL Trees?

A Binary Search Tree is simple and efficient on average, but its performance can degrade badly if the tree becomes skewed.

An AVL Tree is a self-balancing Binary Search Tree, which means it automatically maintains a balanced structure after insertions. This makes search and range query operations much more reliable, especially on large datasets.

In this project:

- **BST** is used as the baseline tree structure
- **AVL Tree** is used as the optimized balanced alternative
- Both are indexed by **average salary**

This makes it easy to compare their performance directly.

---

## Project Structure

```text
job-search-tree-project/
│
├── data/
│   ├── raw/
│   │   └── jobs.csv or jobs.xlsx
│   └── processed/
│       └── cleaned_jobs.csv
│
├── src/
│   ├── preprocess.py
│   ├── models.py
│   ├── bst.py
│   ├── avl.py
│   ├── indexes.py
│   ├── builder.py
│   ├── app.py
│   └── benchmark.py
│
├── results/
│   ├── benchmark_results.txt
│   └── plots/
│
├── README.md
└── requirements.txt