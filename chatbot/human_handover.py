from repository import create_ticket


class HumanHandover:

    def __init__(self):

        self.fallback_message = (
            "I couldn't find the required information. "
            "Your query has been forwarded to a human representative. "
            "Our team will get back to you shortly."
        )

        self.trigger_words = [
            "i couldn't find",
            "i don't know",
            "not available",
            "human representative",
            "not found",
        ]

    def needs_handover(self, response):
        response_lower = response.lower()
        return any(word in response_lower for word in self.trigger_words)

    def check(self, response, user_id=None, last_user_message=None):
        """
        Checks if the bot's response indicates it couldn't help.
        If so, creates a support ticket (if user_id is provided) and
        returns the fallback message shown to the customer.
        """
        if self.needs_handover(response):
            if user_id is not None:
                create_ticket(
                    user_id=user_id,
                    last_user_message=last_user_message or "",
                )
            return self.fallback_message

        return response
