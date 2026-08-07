import os
import unittest
from unittest.mock import patch

from app.abus_app_voice import get_gradio_launch_kwargs


class GradioLaunchConfigTests(unittest.TestCase):
    def test_container_env_uses_broadcast_bind_and_port(self):
        with patch.dict(
            os.environ,
            {
                "DOCKER_CONTAINER": "1",
                "GRADIO_SERVER_NAME": "0.0.0.0",
                "GRADIO_SERVER_PORT": "7870",
            },
            clear=False,
        ):
            kwargs = get_gradio_launch_kwargs()

        self.assertEqual(kwargs["server_name"], "0.0.0.0")
        self.assertEqual(kwargs["server_port"], 7870)


if __name__ == "__main__":
    unittest.main()
