import unittest
from unittest.mock import patch

from gateway_app import (
    call_model,
    EASY_MODEL,
    HARD_MODEL,
    FALLBACK_MODEL,
    LOCAL_FALLBACK_MODEL,
)


def mock_response():
    return {
        "choices": [
            {
                "message": {
                    "content": "Test response"
                }
            }
        ],
        "usage": {
            "prompt_tokens": 10,
            "completion_tokens": 5,
        },
    }


class TestFallback(unittest.TestCase):

    @patch("gateway_app.litellm.completion")
    def test_primary_model_success(self, mock_completion):
        """Primary model succeeds without fallback."""

        mock_completion.return_value = mock_response()

        result = call_model(EASY_MODEL, "Test prompt")

        self.assertEqual(result[1], EASY_MODEL)
        self.assertEqual(mock_completion.call_count, 1)

    @patch("gateway_app.litellm.completion_cost", return_value=0.001)
    @patch("gateway_app.litellm.completion")
    def test_cloud_fallback(self, mock_completion, mock_cost):
        """Primary model fails and cloud fallback succeeds."""

        mock_completion.side_effect = [
            RuntimeError("Primary model failed"),
            mock_response(),
        ]

        result = call_model(HARD_MODEL, "Test prompt")

        self.assertEqual(result[1], FALLBACK_MODEL)
        self.assertEqual(mock_completion.call_count, 2)

    @patch("gateway_app.litellm.completion")
    def test_local_fallback(self, mock_completion):
        """Both cloud models fail and local fallback succeeds."""

        mock_completion.side_effect = [
            TimeoutError("Primary model timed out"),
            RuntimeError("Cloud fallback unavailable"),
            mock_response(),
        ]

        result = call_model(HARD_MODEL, "Test prompt")

        self.assertEqual(result[1], LOCAL_FALLBACK_MODEL)
        self.assertEqual(result[2], 0.0)
        self.assertEqual(mock_completion.call_count, 3)

    @patch("gateway_app.litellm.completion")
    def test_all_models_fail(self, mock_completion):
        """All models fail without an infinite fallback loop."""

        mock_completion.side_effect = RuntimeError(
            "Model unavailable"
        )

        with self.assertRaises(RuntimeError):
            call_model(HARD_MODEL, "Test prompt")

        self.assertEqual(mock_completion.call_count, 3)

        called_models = [
            call.kwargs["model"]
            for call in mock_completion.call_args_list
        ]

        self.assertEqual(
            called_models,
            [
                HARD_MODEL,
                FALLBACK_MODEL,
                LOCAL_FALLBACK_MODEL,
            ],
        )

        self.assertEqual(
            len(called_models),
            len(set(called_models)),
        )

    @patch("gateway_app.litellm.completion")
    def test_easy_route_no_duplicate_models(self, mock_completion):
        """Easy route does not retry the same local model."""

        mock_completion.side_effect = RuntimeError(
            "Model unavailable"
        )

        with self.assertRaises(RuntimeError):
            call_model(EASY_MODEL, "Test prompt")

        self.assertEqual(mock_completion.call_count, 2)

        called_models = [
            call.kwargs["model"]
            for call in mock_completion.call_args_list
        ]

        self.assertEqual(
            called_models,
            [EASY_MODEL, FALLBACK_MODEL],
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)
