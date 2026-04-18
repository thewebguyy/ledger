# 👋 First Contribution Guide

Welcome to the Ledger community! We're excited to have you here.

## 🛠 Setup for Development

1. **Fork the repository** on GitHub.
2. **Clone your fork** locally:
   ```bash
   git clone https://github.com/YOUR_USERNAME/ledger.git
   cd ledger
   ```
3. **Set up a virtual environment**:
   ```bash
   python -m venv venv
   source venv/bin/activate  # or venv\Scripts\activate on Windows
   pip install -r requirements.txt
   ```
4. **Install pre-commit hooks**:
   ```bash
   pre-commit install
   ```

## 🧪 Running Tests
Always run tests before submitting a PR:
```bash
$env:PYTHONPATH="."
pytest
```

## 📝 Making Changes
1. Create a new branch: `git checkout -b feature/your-feature-name`
2. Make your changes.
3. Commit your changes: `git commit -m "Add some feature"` (pre-commit will run here).
4. Push to your fork: `git push origin feature/your-feature-name`
5. Create a Pull Request on GitHub.

## 🔌 Building a Plugin
Check out the [Plugin Developer Guide](plugin_guide.md) for a step-by-step tutorial.

## 💬 Communication
If you have questions, open an issue or join our community discussions!
