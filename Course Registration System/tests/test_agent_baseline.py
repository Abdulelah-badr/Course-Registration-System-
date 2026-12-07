"""Characterization tests for the original Agent wiring (run offline via fake_genai)."""
import unittest

from tests import fake_genai

fake_genai.install()
import agent  # noqa: E402  (must come after the fake is installed)


class AgentWiringTests(unittest.TestCase):
    def test_chat_gets_system_prompt_and_original_five_tools(self):
        agent.Agent("test-key")
        config = fake_genai.Client.last.chats.created[0].config
        self.assertEqual(config.system_instruction, agent.SYSTEM_PROMPT)
        names = {t.__name__ for t in config.tools}
        self.assertTrue({"search_courses", "find_student", "get_student_enrollments",
                         "enroll_student", "drop_course"} <= names)

    def test_busy_model_switches_to_next_model_and_keeps_history(self):
        a = agent.Agent("test-key")
        a.ask("first message")                      # works on model 1
        fake_genai.Client.last.failing_models[agent.MODELS[0]] = 503
        reply = a.ask("second message")             # model 1 busy -> model 2
        self.assertEqual(a.model, agent.MODELS[1])
        self.assertIn("second message", reply)
        self.assertIn(("user", "first message"), a.chat.get_history())

    def test_error_when_every_model_is_busy_is_raised(self):
        a = agent.Agent("test-key")
        for m in agent.MODELS:
            fake_genai.Client.last.failing_models[m] = 429
        with self.assertRaises(fake_genai.APIError):
            a.ask("hello")


class SlowModelTests(unittest.TestCase):
    """Bug found in real testing: the backup model took ~20 s for tool calls and the
    agent gave up at exactly 20 s (504 DEADLINE_EXCEEDED) instead of trying again."""

    def test_timed_out_model_switches_to_next_model(self):
        a = agent.Agent("test-key")
        fake_genai.Client.last.failing_models[agent.MODELS[0]] = 504
        reply = a.ask("Which courses does Dr. Hassan teach?")
        self.assertEqual(a.model, agent.MODELS[1])
        self.assertIn("Dr. Hassan", reply)

    def test_agent_waits_at_least_40_seconds_for_a_reply(self):
        agent.Agent("test-key")
        timeout_ms = fake_genai.Client.last.http_options.timeout
        self.assertGreaterEqual(timeout_ms, 40_000)
