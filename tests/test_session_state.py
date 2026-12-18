import unittest

from modules.ui import reset_policy_chat_history


class PolicySessionStateTests(unittest.TestCase):
    def test_new_pdf_clears_old_chat_histories(self):
        state = {
            "chat_history": [{"role": "assistant", "content": "old"}],
            "assistant_history": [{"role": "assistant", "content": "old"}],
        }

        reset_policy_chat_history(state, b"policy-a")

        self.assertEqual(state["chat_history"], [])
        self.assertEqual(state["assistant_history"], [])

    def test_same_pdf_keeps_current_chat_history(self):
        state = {}
        reset_policy_chat_history(state, b"policy-a")
        state["chat_history"] = [
            {"role": "assistant", "content": "current"}
        ]
        state["assistant_history"] = [
            {"role": "assistant", "content": "current"}
        ]

        reset_policy_chat_history(state, b"policy-a")

        self.assertEqual(
            state["chat_history"][0]["content"],
            "current",
        )
        self.assertEqual(
            state["assistant_history"][0]["content"],
            "current",
        )

    def test_different_pdf_clears_old_chat_histories(self):
        state = {
            "chat_history": [{"role": "assistant", "content": "old"}],
            "assistant_history": [{"role": "assistant", "content": "old"}],
        }
        reset_policy_chat_history(state, b"policy-a")

        reset_policy_chat_history(state, b"policy-b")

        self.assertEqual(state["chat_history"], [])
        self.assertEqual(state["assistant_history"], [])


if __name__ == "__main__":
    unittest.main()
