#!/bin/bash

source .venv/bin/activate
uvicorn main:app --port 8000 2>&1 | awk '{ print strftime("[%Y-%m-%d %H:%M:%S]"), $0; fflush() }'
