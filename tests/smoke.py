"""
Opens a Session against the installed Contact CI Service through Core's
Python binding (python3-contactci), the way an application does, and touches
the shared haptic state. tests/smoke.c does the same through the C API.
No glove is needed. Exits non-zero, saying why, if anything fails.

    python3 tests/smoke.py [service-version-prefix]

With an argument, the Service must report a version that starts with it.
"""

import sys

import contactci


def main() -> int:
    expected = sys.argv[1] if len(sys.argv) > 1 else ""

    with contactci.MutableHapticSession() as session:
        if not session.is_connected():
            print("smoke.py: the Session isn't connected", file=sys.stderr)
            return 1

        version = session.service_version
        print(f"Service version: {version or '(none)'}")
        if not version or not version.startswith(expected):
            print(f'smoke.py: expected a Service version starting with "{expected}"', file=sys.stderr)
            return 1

        # The Session's own haptic state: shared memory the Service created for it.
        session.left.read()
        session.right.read()
        session.signal_changed()

        # The global haptic state: what the Service sends to the gloves.
        session.global_left.read()
        session.global_right.read()

    print("smoke.py: ok")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (contactci.ContactCiError, OSError) as error:   # OSError: Core's library didn't load
        print(f"smoke.py: {error}", file=sys.stderr)
        sys.exit(1)
