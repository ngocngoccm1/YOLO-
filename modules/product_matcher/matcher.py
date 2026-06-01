from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path

from PIL import Image, UnidentifiedImageError

from modules.product_matcher.fuzzy_match import (
    cleanup_candidate_name,
    extract_weight,
    fuzzy_score,
    normalize_weight,
)
from modules.product_matcher.models import (
    ImageProductCandidate,
    MatchResult,
    MatchStatus,
    ProductRecord,
)


class ProductMatcher:
    """Match image-derived product text against standard Excel products."""

    IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".bmp", ".webp", ".tif", ".tiff"}

    def __init__(
        self,
        products: list[ProductRecord],
        match_threshold: float = 85.0,
        possible_threshold: float = 65.0,
        use_ocr: bool = False,
    ) -> None:
        self.products = products
        self.match_threshold = match_threshold
        self.possible_threshold = possible_threshold
        self.use_ocr = use_ocr

    def match_paths(self, paths: list[Path]) -> list[MatchResult]:
        """Process multiple image paths without stopping on one bad image."""
        image_paths = self.collect_images(paths)
        results: list[MatchResult] = []
        for image_path in image_paths:
            try:
                results.append(self.match_image(image_path))
            except Exception as exc:  # noqa: BLE001 - one image must not stop the batch
                results.append(self._error_result(image_path, str(exc)))
        return results

    def collect_images(self, paths: list[Path]) -> list[Path]:
        """Collect image files from selected files or folders."""
        images: list[Path] = []
        for path in paths:
            if path.is_dir():
                images.extend(
                    item
                    for item in sorted(path.rglob("*"))
                    if item.is_file() and item.suffix.lower() in self.IMAGE_EXTENSIONS
                )
            elif path.is_file() and path.suffix.lower() in self.IMAGE_EXTENSIONS:
                images.append(path)
        return images

    def match_image(self, image_path: Path) -> MatchResult:
        """Extract product text from one image and return the best catalog match."""
        if not image_path.exists():
            return self._error_result(image_path, "Image file does not exist.")

        candidate = self.extract_candidate(image_path)
        best_product: ProductRecord | None = None
        best_score = 0.0
        best_reason = "No comparable product text was found."

        for product in self.products:
            name_score = max(
                fuzzy_score(candidate.product_name_detected, product.product_vi),
                fuzzy_score(candidate.product_name_detected, product.product_en),
            )
            score, reason = self._combine_score(
                name_score=name_score,
                detected_weight=candidate.weight_detected,
                product_weight=product.weight,
            )
            if score > best_score:
                best_score = score
                best_product = product
                best_reason = reason

        if best_product is None or best_score < self.possible_threshold:
            return self._not_found_result(candidate, best_score, best_reason)

        status = (
            MatchStatus.MATCH
            if best_score >= self.match_threshold
            else MatchStatus.POSSIBLE_MATCH
        )
        return self._matched_result(candidate, best_product, best_score, status, best_reason)

    def extract_candidate(self, image_path: Path) -> ImageProductCandidate:
        """Extract candidate product name and weight from filename and optional OCR."""
        filename_text = image_path.stem
        ocr_text = self._read_ocr_text(image_path) if self.use_ocr else ""
        source_text = f"{filename_text} {ocr_text}".strip()
        weight = extract_weight(source_text)
        name = cleanup_candidate_name(filename_text)
        if ocr_text and len(cleanup_candidate_name(ocr_text)) > len(name):
            name = cleanup_candidate_name(ocr_text)
        return ImageProductCandidate(
            image_path=image_path,
            file_name=image_path.name,
            product_name_detected=name,
            weight_detected=weight,
            source_text=source_text,
        )

    def _read_ocr_text(self, image_path: Path) -> str:
        try:
            import pytesseract
        except ImportError:
            return ""

        try:
            with Image.open(image_path) as image:
                return str(pytesseract.image_to_string(image))
        except (OSError, UnidentifiedImageError):
            raise ValueError("Image cannot be opened for OCR.")
        except Exception:
            return ""

    def _combine_score(
        self, name_score: float, detected_weight: str, product_weight: str
    ) -> tuple[float, str]:
        detected = normalize_weight(detected_weight)
        expected = normalize_weight(product_weight)
        if detected and expected:
            if detected == expected:
                return min(100.0, name_score * 0.85 + 15.0), "Name and weight matched."
            return max(0.0, name_score * 0.85 - 10.0), (
                f"Name similar but weight differs: detected {detected}, expected {expected}."
            )
        if detected and not expected:
            return name_score * 0.95, "Name matched; standard weight is empty."
        if not detected and expected:
            return name_score * 0.9, "Name matched; detected weight is empty."
        return name_score, "Name matched; no weight available for comparison."

    def _matched_result(
        self,
        candidate: ImageProductCandidate,
        product: ProductRecord,
        score: float,
        status: MatchStatus,
        reason: str,
    ) -> MatchResult:
        return MatchResult(
            file_name=candidate.file_name,
            image_path=str(candidate.image_path),
            product_name_detected=candidate.product_name_detected,
            weight_detected=candidate.weight_detected,
            matched_product_vi=product.product_vi,
            matched_product_en=product.product_en,
            matched_weight=product.weight,
            match_score=score,
            status=status,
            reason=reason,
            processed_time=self._now(),
        )

    def _not_found_result(
        self, candidate: ImageProductCandidate, score: float, reason: str
    ) -> MatchResult:
        return MatchResult(
            file_name=candidate.file_name,
            image_path=str(candidate.image_path),
            product_name_detected=candidate.product_name_detected,
            weight_detected=candidate.weight_detected,
            matched_product_vi="",
            matched_product_en="",
            matched_weight="",
            match_score=score,
            status=MatchStatus.NOT_FOUND,
            reason=reason,
            processed_time=self._now(),
        )

    def _error_result(self, image_path: Path, reason: str) -> MatchResult:
        return MatchResult(
            file_name=image_path.name,
            image_path=str(image_path),
            product_name_detected="",
            weight_detected="",
            matched_product_vi="",
            matched_product_en="",
            matched_weight="",
            match_score=0.0,
            status=MatchStatus.ERROR,
            reason=reason,
            processed_time=self._now(),
        )

    def _now(self) -> str:
        return datetime.now(timezone.utc).isoformat()
