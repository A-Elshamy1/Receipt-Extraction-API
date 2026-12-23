"""A small web page that sends a receipt photo to our API.

The page never runs OCR or the LLM itself. It only calls the API, like any
other customer application would.
"""

import os

import httpx2
import streamlit as st

API_URL = os.environ.get("RECEIPT_API_URL", "http://127.0.0.1:8000")


def request_extraction(name: str, photo: bytes) -> httpx2.Response | None:
    """Send the photo to the API. Return None if the API cannot be reached."""
    try:
        return httpx2.post(
            f"{API_URL}/receipts/extract",
            files={"image": (name, photo)},
            timeout=120,  # the first request is slow while the model loads
        )
    except httpx2.HTTPError:
        return None


def show_result(response: httpx2.Response | None) -> None:
    if response is None:
        st.error("Can't reach the API. Start it, then try again.")
        return
    if response.status_code != 200:
        st.error(response.json().get("detail", "Something went wrong."))
        return

    receipt = response.json()
    st.metric("Total", f"Rp {receipt['total']:,}")
    if receipt["items"]:
        st.table(
            [
                {"Item": item["name"], "Price": f"Rp {item['price']:,}"}
                for item in receipt["items"]
            ]
        )
    else:
        st.info("No items were found on this receipt.")
    st.caption("Read by an AI model. Check the values against the photo.")


st.set_page_config(page_title="Receipt reader", layout="wide")
st.title("Receipt reader")
st.write("Upload a photo of an Indonesian receipt to get its items and total.")

upload = st.file_uploader("Receipt photo", type=["png", "jpg", "jpeg"])

if upload is not None:
    photo_column, result_column = st.columns(2)
    photo_column.image(upload.getvalue())
    with result_column:
        if st.button("Read receipt", type="primary"):
            with st.spinner("Reading the receipt..."):
                result = request_extraction(upload.name, upload.getvalue())
            show_result(result)
