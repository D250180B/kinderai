"""
sorter.py — Face recognition logic for KinderSort.
Optimized for low-resource environments using DeepFace and Pillow.
"""

import logging
import os
from collections.abc import Callable
from pathlib import Path

from deepface import DeepFace
import cv2
import numpy as np
from PIL import Image

from utils import (
    build_output_filename,
    collect_event_images,
    is_image_file,
    safe_copy,
)

class PhotoSorter:
    def __init__(
        self,
        reference_folder: Path,
        events_folder: Path,
        output_folder: Path,
        logger: logging.Logger,
    ) -> None:
        self.reference_folder = reference_folder
        self.events_folder = events_folder
        self.output_folder = output_folder
        self.logger = logger
        
        # Store the RAW PIXELS of the reference photos here
        self._student_encodings = {}

    # ------------------------------------------------------------------
    # Reference loading
    # ------------------------------------------------------------------

    def load_references(
        self,
        progress_callback: Callable[[int, int, str], None] | None = None,
    ) -> list[str]:
        """Load reference photos into raw memory using Pillow to bypass web formats."""
        no_face_names: list[str] = []

        reference_images = sorted(
            p for p in self.reference_folder.iterdir() if is_image_file(p)
        )

        if not reference_images:
            self.logger.warning("No reference images found in %s", self.reference_folder)
            return no_face_names

        total = len(reference_images)
        for current, ref_path in enumerate(reference_images, start=1):
            student_name = ref_path.stem
            if progress_callback:
                progress_callback(current, total, student_name)
            
            try:
                # Use Pillow to read disguised web formats
                img = Image.open(ref_path).convert('RGB')
                img_array = np.array(img)
                # Convert RGB to BGR for DeepFace compatibility
                final_img = cv2.cvtColor(img_array, cv2.COLOR_RGB2BGR)
                
                # Store the raw pixels
                self._student_encodings[student_name] = final_img
                self.logger.info("Validated reference for %s", student_name)

            except Exception as exc:
                self.logger.error("Could not load reference photo %s: %s", ref_path.name, exc)

        self.logger.info("Loaded %d student reference(s)", len(self._student_encodings))
        return no_face_names

    # ------------------------------------------------------------------
    # Main sort loop
    # ------------------------------------------------------------------

    def sort_all(
        self,
        progress_callback: Callable[[int, int, str], None],
        cancelled: Callable[[], bool],
    ) -> dict[str, int]:
        """Sort all event photos using pure matrix comparison."""
        images = collect_event_images(self.events_folder)
        total = len(images)

        counts = {"total": total, "matched": 0, "unmatched": 0, "skipped": 0}

        self.logger.info("Starting DeepFace matrix sort — %d images found", total)

        for current, (image_path, event_name) in enumerate(images, start=1):
            if cancelled():
                self.logger.info("Sort cancelled by user at image %d/%d", current, total)
                break

            progress_callback(current, total, image_path.name)
            output_filename = build_output_filename(event_name, image_path.name)

            try:
                # Use Pillow to read disguised web formats for event photos
                event_pil = Image.open(image_path).convert('RGB')
                event_array = np.array(event_pil)
                event_img = cv2.cvtColor(event_array, cv2.COLOR_RGB2BGR)

                matched_students: set[str] = set()
                
                # Manually compare the event photo pixels against every reference photo
                for student_name, ref_img in self._student_encodings.items():
                    match_result = DeepFace.verify(
                        img1_path=event_img, 
                        img2_path=ref_img, 
                        enforce_detection=False, 
                        silent=True
                    )
                    
                    if match_result.get("verified", False):
                        matched_students.add(student_name)

                if matched_students:
                    for student_name in matched_students:
                        dest_folder = self.output_folder / student_name
                        safe_copy(image_path, dest_folder, output_filename, self.logger)
                        self.logger.info("Matched %s → %s", image_path.name, student_name)
                    counts["matched"] += 1
                else:
                    self.logger.info("No match: %s → _unmatched", image_path.name)
                    safe_copy(image_path, self.output_folder / "_unmatched", output_filename, self.logger)
                    counts["unmatched"] += 1

            except Exception as exc:
                self.logger.error("DeepFace processing failed for %s: %s", image_path.name, exc)
                safe_copy(image_path, self.output_folder / "_unmatched", output_filename, self.logger)
                counts["unmatched"] += 1
                continue

        self.logger.info(
            "Sort complete — total=%d matched=%d unmatched=%d skipped=%d",
            counts["total"], counts["matched"], counts["unmatched"], counts["skipped"],
        )
        return counts
# Optimized for CPU-only execution without NVIDIA CUDA
