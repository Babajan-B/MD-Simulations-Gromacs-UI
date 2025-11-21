# Contributing to FastGROMACS

Thank you for your interest in contributing to FastGROMACS! This document provides guidelines for contributing.

## Getting Started

1. Fork the repository
2. Clone your fork:
   ```bash
   git clone https://github.com/yourusername/FastGROMACS.git
   cd FastGROMACS
   ```

3. Create a development environment:
   ```bash
   mamba env create -f environment.yml
   conda activate fastgromacs
   pip install -e ".[dev]"
   ```

## Development Workflow

1. Create a new branch for your feature:
   ```bash
   git checkout -b feature/your-feature-name
   ```

2. Make your changes and add tests

3. Run tests:
   ```bash
   pytest tests/ -v
   ```

4. Check code style:
   ```bash
   black fastgromacs/
   flake8 fastgromacs/
   mypy fastgromacs/
   ```

5. Commit your changes:
   ```bash
   git add .
   git commit -m "Add your descriptive commit message"
   ```

6. Push to your fork:
   ```bash
   git push origin feature/your-feature-name
   ```

7. Create a Pull Request

## Code Style

- Follow PEP 8 guidelines
- Use Black for code formatting
- Use type hints where appropriate
- Write docstrings for all functions and classes
- Add comments for complex logic

## Testing

- Write tests for new features
- Ensure existing tests pass
- Aim for good test coverage
- Use pytest for testing

## Documentation

- Update README.md if adding new features
- Add docstrings to new functions/classes
- Update examples if needed
- Consider adding to docs/ folder

## Pull Request Guidelines

- Provide a clear description of the changes
- Reference any related issues
- Ensure all tests pass
- Update documentation as needed
- Keep pull requests focused on a single feature/fix

## Reporting Issues

When reporting issues, please include:
- FastGROMACS version
- Python version
- GROMACS version
- Operating system
- Steps to reproduce
- Error messages/logs
- Expected vs actual behavior

## Feature Requests

We welcome feature requests! Please provide:
- Clear description of the feature
- Use case and motivation
- Example usage if possible

## Code of Conduct

- Be respectful and inclusive
- Provide constructive feedback
- Help others learn and grow

## Questions?

Feel free to:
- Open an issue for discussion
- Start a discussion in GitHub Discussions
- Reach out to maintainers

Thank you for contributing to FastGROMACS!
