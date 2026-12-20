from pathlib import Path

from barcode import Code128
from barcode.writer import ImageWriter

from database.connection import PROJECT_ROOT


def save_barcode_image(barcode_value: str, product_name: str) -> Path:
    """Create a Code 128 PNG file for a product and return its path."""
    output_dir = PROJECT_ROOT / "resources" / "barcodes"
    output_dir.mkdir(parents=True, exist_ok=True)
    safe_name = "".join(char for char in product_name if char.isalnum() or char in "-_ ").strip()
    safe_name = safe_name.replace(" ", "_")[:35] or "product"
    output_path = output_dir / f"{safe_name}_{barcode_value}"
    saved_file = Code128(barcode_value, writer=ImageWriter()).save(
        str(output_path),
        options={"write_text": True, "module_height": 15.0, "font_size": 10, "quiet_zone": 3},
    )
    return Path(saved_file)
