"""Tests for the CLI module."""
import json
from click.testing import CliRunner

from wechat_article_pilot.cli import main


class TestCLI:
    """Test CLI commands."""

    def test_version(self):
        """Version command should work."""
        runner = CliRunner()
        result = runner.invoke(main, ["--version"])
        assert result.exit_code == 0
        assert "1.0.0" in result.output

    def test_help(self):
        """Help should display available commands."""
        runner = CliRunner()
        result = runner.invoke(main, ["--help"])
        assert result.exit_code == 0
        assert "account" in result.output
        assert "search" in result.output
        assert "url" in result.output
        assert "config" in result.output
        assert "history" in result.output

    def test_account_help(self):
        """Account command help should display options."""
        runner = CliRunner()
        result = runner.invoke(main, ["account", "--help"])
        assert result.exit_code == 0
        assert "--max-articles" in result.output
        assert "--format" in result.output
        assert "--output" in result.output

    def test_search_help(self):
        """Search command help should display options."""
        runner = CliRunner()
        result = runner.invoke(main, ["search", "--help"])
        assert result.exit_code == 0
        assert "--keyword" not in result.output  # keyword is an argument, not option

    def test_url_help(self):
        """URL command help should display options."""
        runner = CliRunner()
        result = runner.invoke(main, ["url", "--help"])
        assert result.exit_code == 0
        assert "--account" in result.output

    def test_history_empty(self, tmp_path):
        """History command should handle empty history."""
        runner = CliRunner()
        with runner.isolated_filesystem():
            result = runner.invoke(main, ["history"])
            # Should not crash
            assert result.exit_code == 0

    def test_clear_history_cancel(self):
        """Clear history should handle cancel."""
        runner = CliRunner()
        result = runner.invoke(main, ["clear-history"], input="n\n")
        assert result.exit_code == 0
        assert "Cancelled" in result.output
