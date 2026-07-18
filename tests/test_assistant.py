import unittest

from assistant import VoiceAssistant


class VoiceAssistantTests(unittest.TestCase):
    def setUp(self):
        self.assistant = VoiceAssistant()

    def test_greeting_response(self):
        response = self.assistant.handle_command("hello")
        self.assertIn("Hello", response)

    def test_time_response(self):
        response = self.assistant.handle_command("what time is it")
        self.assertIn("The time is", response)

    def test_date_response(self):
        response = self.assistant.handle_command("what date is it")
        self.assertIn("Today is", response)

    def test_search_query_extraction(self):
        self.assertEqual(self.assistant._extract_search_query("search web for python tutorials"), "python tutorials")

    def test_target_extraction(self):
        self.assertEqual(self.assistant._extract_target("open notepad"), "notepad")

    def test_voice_status_reports_missing_runtime(self):
        status = self.assistant.get_voice_status()
        self.assertTrue(status)
        self.assertIn("voice", status.lower())


if __name__ == "__main__":
    unittest.main()
