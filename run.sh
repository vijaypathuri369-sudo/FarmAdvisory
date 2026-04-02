#!/usr/bin/env bash
set -e

npm --prefix frontend install
npm --prefix frontend run build
python app.py