"""
Tests for core functionality.
"""

import json
import tempfile
import os
from pathlib import Path
import pytest

from preparelist.core import (
    has_special_chars,
    load_transformation_config,
    transform_text,
    split_wordlist,
    transform_wordlist,
)


class TestHasSpecialChars:
    """Test has_special_chars function."""

    def test_ascii_only(self):
        assert not has_special_chars("hello")
        assert not has_special_chars("Hello World 123")
        assert not has_special_chars("test_password")

    def test_with_special_chars(self):
        assert has_special_chars("Šime")
        assert has_special_chars("café")
        assert has_special_chars("Željko")
        assert has_special_chars("Đuro")


class TestTransformText:
    """Test transform_text function."""

    def test_simple_transformation(self):
        transformations = {"š": "s", "Š": "S"}
        result, was_transformed = transform_text("Šime", transformations)
        assert result == "Sime"
        assert was_transformed is True

        result, was_transformed = transform_text("koš", transformations)
        assert result == "kos"
        assert was_transformed is True

    def test_multi_char_transformation(self):
        transformations = {"Š": "Sh", "š": "sh"}
        result, was_transformed = transform_text("Šime", transformations)
        assert result == "Shime"
        assert was_transformed is True

        result, was_transformed = transform_text("koš", transformations)
        assert result == "kosh"
        assert was_transformed is True

    def test_case_insensitive(self):
        transformations = {"š": "sh"}
        result, was_transformed = transform_text("Šime", transformations, case_sensitive=False)
        assert result == "Shime"
        assert was_transformed is True

    def test_multi_char_sequence(self):
        transformations = {"Dž": "Dz", "dž": "dz"}
        result, was_transformed = transform_text("Džimi", transformations)
        assert result == "Dzimi"
        assert was_transformed is True

    def test_titlecase_multi_char(self):
        """Test titlecase generation for multi-character sequences."""
        transformations = {"nj": "ǌ"}

        # Without titlecase flag, "Nj" won't match
        result, was_transformed = transform_text("Njujork", transformations, handle_titlecase=False)
        assert result == "Njujork"  # No transformation
        assert was_transformed is False

        # With titlecase flag, "Nj" should match
        result, was_transformed = transform_text("Njujork", transformations, handle_titlecase=True)
        assert result == "Ǌujork"  # Transformed to titlecase unicode
        assert was_transformed is True

        # Lowercase should still work
        result, was_transformed = transform_text("njujork", transformations, handle_titlecase=True)
        assert result == "ǌujork"
        assert was_transformed is True

    def test_titlecase_multiple_sequences(self):
        """Test titlecase with multiple multi-character sequences."""
        transformations = {"nj": "ǌ", "lj": "ǉ", "dž": "ǆ"}

        # Test various cases
        result, was_transformed = transform_text("Ljubljana", transformations, handle_titlecase=True)
        assert result == "Ǉubljana"
        assert was_transformed is True

        result, was_transformed = transform_text("Njemacka", transformations, handle_titlecase=True)
        assert result == "Ǌemacka"
        assert was_transformed is True

    def test_titlecase_with_explicit_mapping(self):
        """Test that explicit mappings take precedence over generated titlecase."""
        transformations = {"nj": "ǌ", "Nj": "X"}  # Explicit Nj mapping

        # The explicit mapping should be used
        result, was_transformed = transform_text("Njujork", transformations, handle_titlecase=True)
        assert result == "Xujork"  # Uses explicit "Nj" -> "X"
        assert was_transformed is True

    def test_no_transformation(self):
        """Test that was_transformed is False when no transformation occurs."""
        transformations = {"š": "s"}

        result, was_transformed = transform_text("hello", transformations)
        assert result == "hello"
        assert was_transformed is False


class TestLoadTransformationConfig:
    """Test load_transformation_config function."""

    def test_load_valid_config(self):
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
            config_path = f.name
            json.dump({"š": "s", "Š": "S"}, f)

        try:
            config = load_transformation_config(config_path)
            assert config == {"š": "s", "Š": "S"}
        finally:
            os.unlink(config_path)

    def test_file_not_found(self):
        with pytest.raises(FileNotFoundError):
            load_transformation_config("nonexistent.json")

    def test_invalid_json(self):
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
            config_path = f.name
            f.write("not valid json")

        try:
            with pytest.raises(json.JSONDecodeError):
                load_transformation_config(config_path)
        finally:
            os.unlink(config_path)


class TestSplitWordlist:
    """Test split_wordlist function."""

    def test_split_basic(self):
        # Create temporary input file
        with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False, encoding='utf-8') as f:
            input_path = f.name
            f.write("hello\n")
            f.write("world\n")
            f.write("Šime\n")
            f.write("café\n")
            f.write("test\n")

        with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False) as f:
            special_path = f.name
        with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False) as f:
            normal_path = f.name

        try:
            special_count, normal_count = split_wordlist(
                input_path, special_path, normal_path
            )

            assert special_count == 2  # Šime, café
            assert normal_count == 3   # hello, world, test

            # Verify contents
            with open(special_path, 'r', encoding='utf-8') as f:
                special_words = f.read().strip().split('\n')
            with open(normal_path, 'r', encoding='utf-8') as f:
                normal_words = f.read().strip().split('\n')

            assert "Šime" in special_words
            assert "café" in special_words
            assert "hello" in normal_words
            assert "world" in normal_words
            assert "test" in normal_words

        finally:
            os.unlink(input_path)
            os.unlink(special_path)
            os.unlink(normal_path)


class TestTransformWordlist:
    """Test transform_wordlist function."""

    def test_transform_basic(self):
        # Create temporary input file
        with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False, encoding='utf-8') as f:
            input_path = f.name
            f.write("Šime\n")
            f.write("koš\n")
            f.write("hello\n")

        with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False) as f:
            output_path = f.name

        transformations = {"Š": "S", "š": "s"}

        try:
            total_lines, lines_written = transform_wordlist(
                input_path, output_path, transformations
            )

            assert total_lines == 3
            assert lines_written == 3

            # Verify contents
            with open(output_path, 'r', encoding='utf-8') as f:
                lines = f.read().strip().split('\n')

            assert lines[0] == "Sime"
            assert lines[1] == "kos"
            assert lines[2] == "hello"

        finally:
            os.unlink(input_path)
            os.unlink(output_path)

    def test_transform_case_insensitive(self):
        # Create temporary input file
        with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False, encoding='utf-8') as f:
            input_path = f.name
            f.write("Šime\n")
            f.write("ŠIME\n")

        with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False) as f:
            output_path = f.name

        transformations = {"š": "sh"}

        try:
            total_lines, lines_written = transform_wordlist(
                input_path, output_path, transformations, case_sensitive=False
            )

            assert total_lines == 2
            assert lines_written == 2

            # Verify contents
            with open(output_path, 'r', encoding='utf-8') as f:
                lines = f.read().strip().split('\n')

            assert lines[0] == "Shime"
            assert lines[1] == "SHIME"

        finally:
            os.unlink(input_path)
            os.unlink(output_path)

    def test_transform_titlecase(self):
        """Test transform_wordlist with titlecase handling."""
        # Create temporary input file
        with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False, encoding='utf-8') as f:
            input_path = f.name
            f.write("njujork\n")
            f.write("Njujork\n")
            f.write("NJUJORK\n")
            f.write("Ljubljana\n")

        with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False) as f:
            output_path = f.name

        transformations = {"nj": "ǌ", "lj": "ǉ"}

        try:
            total_lines, lines_written = transform_wordlist(
                input_path, output_path, transformations, handle_titlecase=True
            )

            assert total_lines == 4
            assert lines_written == 4

            # Verify contents
            with open(output_path, 'r', encoding='utf-8') as f:
                lines = f.read().strip().split('\n')

            assert lines[0] == "ǌujork"     # lowercase nj -> ǌ
            assert lines[1] == "Ǌujork"     # titlecase Nj -> Ǌ (generated)
            assert lines[2] == "NJUJORK"    # uppercase NJ not transformed (only lowercase in config)
            assert lines[3] == "Ǉubljana"   # titlecase Lj -> Ǉ (generated)

        finally:
            os.unlink(input_path)
            os.unlink(output_path)

    def test_transform_only_transformed(self):
        """Test transform_wordlist with only_transformed flag."""
        # Create temporary input file with mixed content
        with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False, encoding='utf-8') as f:
            input_path = f.name
            f.write("password\n")      # No transformation
            f.write("Njujork\n")       # Should be transformed
            f.write("admin\n")         # No transformation
            f.write("Ljubljana\n")     # Should be transformed
            f.write("hello\n")         # No transformation

        with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False) as f:
            output_path = f.name

        transformations = {"nj": "ǌ", "lj": "ǉ"}

        try:
            total_lines, lines_written = transform_wordlist(
                input_path, output_path, transformations,
                handle_titlecase=True,
                only_transformed=True
            )

            assert total_lines == 5       # Read all 5 lines
            assert lines_written == 2     # But only wrote 2 transformed lines

            # Verify only transformed lines were written
            with open(output_path, 'r', encoding='utf-8') as f:
                lines = f.read().strip().split('\n')

            assert len(lines) == 2
            assert lines[0] == "Ǌujork"     # Transformed from Njujork
            assert lines[1] == "Ǉubljana"   # Transformed from Ljubljana

        finally:
            os.unlink(input_path)
            os.unlink(output_path)
