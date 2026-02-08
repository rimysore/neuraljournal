# Contributing to NeuralJournal

Thank you for your interest in contributing to NeuralJournal! 🎉

## Getting Started

1. Fork the repository
2. Clone your fork
3. Create a new branch for your feature
4. Make your changes
5. Submit a pull request

## Development Setup

```bash
# Clone the repo
git clone https://github.com/yourusername/neuraljournal.git
cd neuraljournal

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
cd backend && pip install -r requirements.txt
cd ../frontend && pip install -r requirements.txt

# Set up environment variables
cp .env.example .env
# Edit .env and add your API keys
```

## Code Style

- **Python**: Follow PEP 8
- **Formatting**: Use `black` for code formatting
- **Linting**: Run `flake8` before committing
- **Type hints**: Use type hints where possible

```bash
# Format code
black app/

# Lint
flake8 app/

# Type check
mypy app/
```

## Testing

```bash
# Run tests
pytest tests/ -v

# With coverage
pytest tests/ --cov=app --cov-report=html
```

## Commit Messages

Follow conventional commits:

- `feat:` New feature
- `fix:` Bug fix
- `docs:` Documentation changes
- `style:` Code style changes
- `refactor:` Code refactoring
- `test:` Adding tests
- `chore:` Maintenance tasks

Example: `feat: add Gmail connector with OAuth flow`

## Pull Request Process

1. Update documentation if needed
2. Add tests for new features
3. Ensure all tests pass
4. Update the CHANGELOG.md
5. Reference any related issues

## Areas to Contribute

### High Priority
- 🔌 Additional data connectors (Notion, Slack, etc.)
- 🧠 New agent types (Learning Agent, Connection Agent)
- 📊 Better visualization for knowledge graph
- 🔒 Enhanced security features
- 📱 Mobile responsiveness

### Good First Issues
- 📝 Documentation improvements
- 🐛 Bug fixes
- 🎨 UI/UX enhancements
- ✅ Adding tests
- 🌐 Internationalization

## Code of Conduct

- Be respectful and inclusive
- Welcome newcomers
- Focus on constructive feedback
- Assume good intentions

## Questions?

- Open an issue for bugs or feature requests
- Join our discussions for questions
- Reach out to maintainers for guidance

## License

By contributing, you agree that your contributions will be licensed under the MIT License.

---

**Thank you for making NeuralJournal better! 🙏**
