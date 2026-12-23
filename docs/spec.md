# Spec: Receipt Extraction API

## Problem
People copy receipt data into other systems by hand. It is slow and error-prone.

## User
A developer whose expense or accounting system needs structured receipt data.

## In scope
- Accept one receipt image per request
- Return line items and totals as validated JSON
- Return a clear error when a receipt cannot be read
- Measure accuracy per field on CORD

## Out of scope
- User accounts, a web interface, storing receipts
- Training a model

## Success criteria
- Every successful response matches the schema
- Accuracy per field and latency are reported in the README
- Accuracy target: set after measuring a simple baseline

## Risks
- OCR errors on blurry photos
- The model inventing values that are not on the receipt
- 4 GB of GPU memory limits model size
- Public CORD labels omit store and payment information, so those
  fields cannot be evaluated with it
