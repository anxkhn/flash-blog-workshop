# Contributing to Flash-Blog

Thank you for your interest in contributing! This guide will help you understand the contribution process.

## Table of Contents

1. [Getting Started](#getting-started)
2. [Development Setup](#development-setup)
3. [Workflow](#workflow)
4. [Code Style](#code-style)
5. [Testing](#testing)
6. [Pull Request Guidelines](#pull-request-guidelines)
7. [Common Mistakes to Avoid](#common-mistakes-to-avoid)

## Getting Started

### Prerequisites

- Python 3.13 or higher
- uv package manager (recommended) or pip
- Git

### Fork and Clone

1. Fork the repository on GitHub
2. Clone your fork locally:
```bash
git clone https://github.com/YOUR_USERNAME/flash-blog-workshop.git
cd flash-blog-workshop
```

3. Add the upstream remote:
```bash
git remote add upstream https://github.com/anxkhn/flash-blog-workshop.git
```

## Development Setup

1. Install dependencies:
```bash
uv sync
```

2. Create a branch for your changes:
```bash
git checkout -b feature/your-feature-name
```

3. Run the application to verify setup:
```bash
uv run flask --app run:app run
```

## Workflow

### 1. Find an Issue

Browse [open issues](../../issues) and find one that interests you. Issues are labeled by difficulty:

- `good-first-issue`: Perfect for beginners
- `intermediate`: Requires some familiarity
- `advanced`: Challenging but rewarding

### 2. Claim the Issue

Comment on the issue to let others know you are working on it.

### 3. Make Your Changes

- Write clean, readable code
- Follow the existing code style
- Add tests if applicable
- Update documentation if needed

### 4. Commit Your Changes

We follow conventional commits:

```
<type>(<scope>): <subject>

<body>

<footer>
```

**Types:**
- `feat`: New feature
- `fix`: Bug fix
- `docs`: Documentation only
- `style`: Code style changes (formatting)
- `refactor`: Code refactoring
- `test`: Adding or updating tests
- `chore`: Maintenance tasks

**Examples:**
```
fix(auth): correct password validation error message
feat(blog): add draft post functionality
docs(readme): update installation instructions
```

### 5. Push and Create PR

```bash
git push origin feature/your-feature-name
```

Then create a pull request on GitHub.

## Code Style

This project uses Ruff for linting and formatting.

### Run Linter

```bash
uv run ruff check .
```

### Auto-fix Issues

```bash
uv run ruff check --fix .
```

### Format Code

```bash
uv run ruff format .
```

### Style Guidelines

1. **Indentation**: 4 spaces
2. **Line Length**: 88 characters max
3. **Imports**: Sorted automatically by Ruff
4. **Quotes**: Double quotes for strings
5. **Docstrings**: Not required but encouraged for complex functions

## Testing

### Run All Tests

```bash
uv run pytest
```

### Run Specific Tests

```bash
uv run pytest tests/test_auth.py -v
```

### Run with Coverage

```bash
uv run pytest --cov=flash_blog
```

### Writing Tests

- Place tests in the `tests/` directory
- Name test files `test_*.py`
- Name test functions `test_*`
- Use the fixtures provided in `conftest.py`

Example:
```python
def test_new_feature(client):
    response = client.get("/new-endpoint")
    assert response.status_code == 200
```

## Pull Request Guidelines

### PR Title

Use the same format as commit messages:
```
fix(auth): correct password validation
```

### PR Description

Include:
1. **Summary**: What changed and why
2. **Related Issue**: Link to the issue being addressed
3. **Testing**: How you tested your changes
4. **Screenshots**: If applicable

### Before Submitting

- [ ] Code passes Ruff linting
- [ ] Code is formatted with Ruff
- [ ] All tests pass
- [ ] New tests added for new functionality
- [ ] Documentation updated if needed

### After Submission

- Respond to review feedback promptly
- Make requested changes in new commits
- Keep the PR focused on the original issue

## Common Mistakes to Avoid

1. **Not reading the issue carefully**: Make sure you understand what is being asked
2. **Skipping tests**: Always verify your changes work
3. **Committing unrelated changes**: Keep commits focused
4. **Not pulling upstream changes**: Sync with upstream before submitting PR
5. **Ignoring code style**: Run Ruff before committing

## Getting Help

- Check existing issues and PRs first
- Ask questions in issue comments
- Review the documentation in `README.md`

Thank you for contributing!