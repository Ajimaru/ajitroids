"""Tests for input utilities and action bindings."""

# Pytest fixtures are injected by parameter name, often only for their side effects.
# pylint: disable=unused-argument

import types

import modul.settings as settings_mod
from modul import input_utils


def test_get_action_binding_default(monkeypatch):
    """Without runtime settings the default binding is returned."""
    # Ensure no runtime settings
    monkeypatch.delattr(settings_mod, "current_settings", raising=False)
    assert input_utils.get_action_binding("shoot") == "K_SPACE"


def test_get_action_binding_from_settings(monkeypatch):
    """A binding stored in the settings wins over the default."""
    s = types.SimpleNamespace(controls={"shoot": "space"})
    monkeypatch.setattr(settings_mod, "current_settings", s)
    assert input_utils.get_action_binding("shoot") == "space"


def test_get_action_keycode_keyboard(monkeypatch):
    """A keyboard binding resolves to its pygame keycode."""
    # Mock pygame.key.key_code
    monkeypatch.setattr(input_utils.pygame.key, "key_code", lambda name: 32)
    s = types.SimpleNamespace(controls={"shoot": "space"})
    monkeypatch.setattr(settings_mod, "current_settings", s)
    assert input_utils.get_action_keycode("shoot") == 32


def test_is_action_pressed_keyboard(monkeypatch):
    """A held keyboard key reports its action as pressed."""
    # Simulate key pressed array where index 32 is True
    keys = [False] * 512
    keys[32] = True
    monkeypatch.setattr(input_utils.pygame.key, "key_code", lambda name: 32)
    monkeypatch.setattr(input_utils.pygame.key, "get_pressed", lambda: keys)
    s = types.SimpleNamespace(controls={"shoot": "space"})
    monkeypatch.setattr(settings_mod, "current_settings", s)
    assert input_utils.is_action_pressed("shoot") is True


def test_is_action_pressed_joy_button(monkeypatch):
    """A held joystick button reports its action as pressed."""
    # Mock joystick
    class DummyJoy:
        """Joystick stand-in with only button 1 held."""
        def init(self):
            """Match the pygame joystick API."""

        def get_button(self, b):
            """Report button 1 as held."""
            return 1 if b == 1 else 0

        def get_axis(self, a):
            """Report a centred axis."""
            return 0.0

        def get_hat(self, h):
            """Report a centred hat."""
            return (0, 0)

    monkeypatch.setattr(input_utils.pygame.joystick, "get_count", lambda: 1)
    monkeypatch.setattr(input_utils.pygame.joystick, "Joystick", lambda idx: DummyJoy())

    s = types.SimpleNamespace(controls={"shoot": "JOY0_BUTTON1"})
    monkeypatch.setattr(settings_mod, "current_settings", s)
    assert input_utils.is_action_pressed("shoot") is True
