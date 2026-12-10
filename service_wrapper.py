"""Service wrapper that runs the travel budget function chain with Semantic Kernel.

``TravelBudgetService`` creates a Semantic Kernel ``Kernel``, registers the
``TravelBudgetPlugin`` and calls its functions in this order:

    load_expenses -> validate_expenses -> calculate_budget -> generate_report

The real output of each function is passed as the input of the next one.
"""

import json
import logging
from pathlib import Path

from semantic_kernel import Kernel
from semantic_kernel.exceptions import KernelException

from plugins.travel_budget_plugin import TravelBudgetError, TravelBudgetPlugin, validate_budget

# Semantic Kernel prints its own error logs when a plugin function fails.
# This wrapper reports errors clearly itself, so the extra log lines are hidden.
logging.getLogger("semantic_kernel").setLevel(logging.CRITICAL)


class TravelBudgetServiceError(Exception):
    """Error raised by the service wrapper. It says which stage failed and why."""

    def __init__(self, stage: str, message: str):
        self.stage = stage
        self.message = message
        super().__init__(f"[{stage}] {message}")


class TravelBudgetService:
    """Manages the Semantic Kernel, the plugin and the order of function calls."""

    PLUGIN_NAME = "travel_budget"

    def __init__(self, kernel: Kernel = None):
        self.kernel = kernel if kernel is not None else Kernel()          # initialise Semantic Kernel
        self.plugin = self.kernel.add_plugin(TravelBudgetPlugin(), plugin_name=self.PLUGIN_NAME)

    # ------------------------------------------------------------------
    # Low-level call: every stage goes through kernel.invoke
    # ------------------------------------------------------------------
    async def _invoke(self, stage: str, function_name: str, **arguments) -> str:
        try:
            result = await self.kernel.invoke(
                plugin_name=self.PLUGIN_NAME, function_name=function_name, **arguments
            )
        except KernelException as exc:
            # Semantic Kernel hides the real reason inside exc.__cause__.
            reason = exc.__cause__ or exc
            raise TravelBudgetServiceError(stage, str(reason)) from exc
        except TravelBudgetError as exc:
            raise TravelBudgetServiceError(stage, str(exc)) from exc
        if result is None or not isinstance(result.value, str):
            raise TravelBudgetServiceError(stage, f"Function '{function_name}' returned no text.")
        return result.value

    # ------------------------------------------------------------------
    # One method per stage (each can also be used on its own)
    # ------------------------------------------------------------------
    async def load(self, source: str) -> str:
        return await self._invoke("load", "load_expenses", source=source)

    async def validate(self, loaded_json: str) -> str:
        return await self._invoke("validate", "validate_expenses", loaded_json=loaded_json)

    async def calculate(self, cleaned_json: str, budget: float) -> str:
        return await self._invoke("calculate", "calculate_budget",
                                  cleaned_json=cleaned_json, budget=validate_budget(budget))

    async def report(self, analysis_json: str) -> str:
        return await self._invoke("report", "generate_report", analysis_json=analysis_json)

    # ------------------------------------------------------------------
    # The full chain
    # ------------------------------------------------------------------
    @staticmethod
    def _to_source_text(source) -> str:
        """Turn a file path, JSON text or a list of records into the text load_expenses expects."""
        if isinstance(source, (str, Path)):
            return str(source)
        if isinstance(source, list):
            try:
                return json.dumps(source)
            except TypeError as exc:
                raise TravelBudgetServiceError("input", f"Records cannot be converted to JSON: {exc}") from None
        raise TravelBudgetServiceError(
            "input", "Source must be a file path, JSON text or a list of records, "
                     f"not {type(source).__name__}.")

    async def run_chain(self, source, budget, show_steps: bool = True) -> dict:
        """Run all four stages in order and return every stage's output.

        ``source`` may be a JSON file path, JSON text or a list of dictionaries.
        Raises ``TravelBudgetServiceError`` if any stage fails.
        """
        # Check the inputs first so that mistakes are reported before any work is done.
        # (Semantic Kernel would silently turn True into 1.0, so budget is checked here.)
        try:
            validate_budget(budget)
        except TravelBudgetError as exc:
            raise TravelBudgetServiceError("input", str(exc)) from None
        source_text = self._to_source_text(source)

        loaded = await self.load(source_text)
        self._show(show_steps, "STAGE 1 - load_expenses (output)", self._pretty(loaded))

        cleaned = await self.validate(loaded)              # output of stage 1 is the input of stage 2
        self._show(show_steps, "STAGE 2 - validate_expenses (output)", self._pretty(cleaned))

        analysis = await self.calculate(cleaned, budget)   # output of stage 2 is the input of stage 3
        self._show(show_steps, "STAGE 3 - calculate_budget (output)", self._pretty(analysis))

        report_text = await self.report(analysis)          # output of stage 3 is the input of stage 4
        self._show(show_steps, "STAGE 4 - generate_report (final report)", report_text)

        return {
            "loaded": json.loads(loaded),
            "cleaned": json.loads(cleaned),
            "analysis": json.loads(analysis),
            "report": report_text,
        }

    # ------------------------------------------------------------------
    # Printing helpers
    # ------------------------------------------------------------------
    @staticmethod
    def _pretty(json_text: str) -> str:
        """Readable view of a JSON stage output: one line per record, nested items indented."""
        data = json.loads(json_text)
        lines = []
        for key, value in data.items():
            if isinstance(value, list) and value:
                lines.append(f"{key}:")
                lines += [f"  {json.dumps(item)}" for item in value]
            elif isinstance(value, dict):
                lines.append(f"{key}:")
                lines += [f"  {name}: {amount}" for name, amount in value.items()]
            else:
                lines.append(f"{key}: {json.dumps(value)}")
        return "\n".join(lines)

    @staticmethod
    def _show(enabled: bool, title: str, body: str) -> None:
        if enabled:
            print(f"\n{'-' * 60}\n{title}\n{'-' * 60}\n{body}")
