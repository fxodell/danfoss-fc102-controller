# Contributing to Danfoss FC102 Controller

Thank you for your interest in contributing! This project aims to provide a reliable, production-ready tool for Modbus communication with Danfoss FC102 drives.

## Getting Started

1. Fork the repository
2. Create a feature branch: `git checkout -b feature/your-feature-name`
3. Set up the development environment:
   ```bash
   python -m venv .venv
   .venv\Scripts\activate  # Windows
   source .venv/bin/activate  # Linux/macOS
   pip install -r requirements.txt
   ```

## Development Guidelines

### Code Style
- Follow PEP 8 Python style guidelines
- Use type hints where appropriate
- Add docstrings to all public functions and classes
- Keep functions focused and modular

### Testing
- Run the test suite: `python test_application.py`
- Validate project structure: `python validate_structure.py`
- Test with actual FC102 hardware when possible
- Ensure cross-platform compatibility

### Modbus Protocol
- Follow Danfoss FC102 documentation for register mappings
- Implement proper error handling for Modbus communication
- Test both TCP and RTU protocols
- Validate data type conversions thoroughly

## Areas for Contribution

### New Drive Support
- Add support for other Danfoss VLT drives (FC101, FC301, FC302)
- Implement drive-specific register mappings
- Create configuration templates for different models

### Protocol Extensions
- Additional Modbus features (device identification, diagnostics)
- Support for other industrial protocols (EtherNet/IP, Profinet)
- Enhanced error detection and recovery

### GUI Enhancements
- Dark mode theme support
- Advanced charting and data visualization
- Customizable dashboard layouts
- Multi-language support

### Documentation
- Video tutorials and setup guides
- More comprehensive examples
- Translation to other languages
- API reference documentation

### Testing
- Automated test suite expansion
- Hardware-in-the-loop testing
- Performance benchmarking
- Cross-platform validation

### Performance
- Optimization for large-scale deployments
- Memory usage improvements
- Faster data processing algorithms
- Background task optimization

## Submitting Changes

1. Ensure all tests pass: `python test_application.py`
2. Update documentation if needed
3. Follow the existing commit message format:
   ```
   feat: add new drive support for FC301
   fix: resolve connection timeout issue
   docs: update installation guide
   ```
4. Submit a pull request with clear description of changes
5. Include screenshots for GUI changes
6. Reference any related issues

## Code Review Process

- All changes require review before merging
- Reviewers will check for code quality, testing, and documentation
- Address feedback promptly and professionally
- Large changes may require design discussion first

## Bug Reports

When reporting bugs, please include:
- Python version and operating system
- PyModbus version
- Complete error messages and stack traces
- Steps to reproduce the issue
- Expected vs. actual behavior

## Feature Requests

For new features:
- Describe the use case and benefits
- Provide examples of how it would be used
- Consider backward compatibility
- Discuss implementation approach if possible

## Questions and Support

- **General Questions**: Open a GitHub discussion
- **Bug Reports**: Create an issue with the bug template
- **Feature Requests**: Create an issue with the feature template
- **Security Issues**: Email maintainers privately

## Code of Conduct

- Be respectful and professional in all interactions
- Welcome newcomers and help them get started
- Focus on constructive feedback and solutions
- Respect different perspectives and experience levels

Thank you for helping make the Danfoss FC102 Controller better for everyone!
