from __future__ import annotations

import sys

from ai_pet_agent.core.app import PetAgentApp


def main() -> int:
    app = PetAgentApp()
    return app.run(sys.argv)


if __name__ == "__main__":
    raise SystemExit(main())
