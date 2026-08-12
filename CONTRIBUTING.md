# Contributing to PromptStash

First off, thank you for considering contributing to PromptStash! It's people like you that make the open-source community such an amazing place to learn, inspire, and create.

## 🛠️ Development Workflow

We follow a standard Fork & Pull Request workflow:

1. **Fork the repository** to your own GitHub account.
2. **Clone the project** to your local machine.
3. **Create a branch** for your feature or bugfix (`git checkout -b feature/amazing-feature`).
4. **Install dependencies** using pip: `pip install -e ".[dev]"`.
5. **Make your changes** and test them thoroughly.
6. **Run tests** using `pytest tests/`.
7. **Commit your changes** with descriptive commit messages.
8. **Push your branch** to your fork.
9. **Open a Pull Request** against the `main` branch of the official PromptStash repository.

## 🧪 Testing Guidelines
- All new features must include appropriate unit tests.
- We use `pytest` for testing. Ensure you run the full test suite before submitting a PR.
- Aim to maintain or improve the current test coverage.

## 🎨 Code Style
- We follow PEP 8 for Python code formatting.
- Please run `black` and `isort` on your codebase before submitting.
- Use type hints (`typing`) wherever possible.

## 🐛 Reporting Bugs
If you find a bug, please create an issue on GitHub. Include:
- A clear, descriptive title.
- Steps to reproduce the bug.
- The expected behavior and the actual behavior.
- Any relevant logs or output.

Happy coding, and thanks for helping make PromptStash better!
