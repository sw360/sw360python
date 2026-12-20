<!--
# SPDX-FileCopyrightText: (c) 2026 Siemens
# SPDX-License-Identifier: MIT
-->

# AGENTS.md

This project is a Python library that implements the REST API for SW360, an
open-source enterprise component management system developed by the Eclipse
Foundation.

## General

- Use `poetry` to manage the project.
- Use `requests` for HTTP communication.
- Use `pytest` for unit testing.
- Use `responses` for mocking HTTP requests.

## Code Style

- use `flake8`
- use `isort`
- use type hints

## Naming Conventions

- Follow PEP 8 naming conventions
- Use ALL_CAPS for constants

## Code Quality

- Use meaningful variable and function names that clearly describe their purpose
- Include helpful comments for complex logic
- Add error handling for user inputs and API calls
- Use type hints throughout the codebase for better IDE support
- Include docstrings for all public methods

## Checks

Run all quality checks with `RunChecks.ps1` (flake8, markdownlint, isort,
mypy, codespell) and the unit tests with `poetry run pytest`.

## Code Review

When asked to review code, act as an experienced senior developer and check
the code for quality, best practices, and adherence to these guidelines.

- Analyze code quality, structure, and best practices
- Identify potential bugs, security issues, or performance problems
- Consider the usability and backward compatibility of the public API
- Ask clarifying questions about design decisions when appropriate
- Structure feedback with clear headings and specific examples from the code
- Explain what should be changed and why, but do not make code changes

## PR instructions

- Title format: [<project_name>] Title
