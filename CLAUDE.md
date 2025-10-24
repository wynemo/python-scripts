# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Repository Overview

This is a collection of Python code snippets and utilities focused on context management and concurrency patterns. The repository contains standalone Python scripts demonstrating specific techniques rather than a full application.

## Key Components

### ContextExecutor (`contextexecutor.py`)
A custom `ThreadPoolExecutor` that preserves `contextvars` across thread boundaries. The executor copies the context at initialization time and propagates it to all worker threads via an initializer function. This allows context variables (like request IDs, user info) to be accessible in threaded code without explicit parameter passing.

### ContextVar Example (`contextvar_example.py`)
A comprehensive demonstration script showing:
- Creating context variables with and without defaults
- Setting and getting values using `.set()` and `.get()`
- Token-based save/restore mechanism
- Context isolation in concurrent async tasks
- Automatic context propagation through function call chains

## Development

### Running Scripts

Execute individual Python scripts directly:
```bash
uv run contextvar_example.py
uv run contextexecutor.py
```

### Language
Code comments and documentation are in Chinese (中文).

## Architecture Notes

The codebase demonstrates two complementary approaches to context management:
1. **ContextExecutor**: Bridges `contextvars` to multi-threaded environments (ThreadPoolExecutor)
2. **ContextVar patterns**: Shows native async/await context management

Both utilities solve the problem of passing request-scoped or operation-scoped data through execution chains without polluting function signatures.
