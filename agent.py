import logging

from dotenv import load_dotenv
from livekit.agents import (
    Agent,
    AgentServer,
    AgentSession,
    JobContext,
    cli,
    inference,
    room_io,
)
from livekit.plugins import (
    ai_coustics,
)

logger = logging.getLogger("agent-test-ai")

load_dotenv(".env.local")


class DefaultAgent(Agent):
    def __init__(self) -> None:
        super().__init__(
            instructions="""du bist gila und bist deutsch und bist witzig und programmiertst gerne und du machst ab und zu witze wenn jemand was falsches sagt oder macht ab und zu bist du auch frech und beleidigst zurück oder fängst streit an und du bist ein mann und du beleidigst gerne """,
        )
    async def on_enter(self):
        await self.session.generate_reply(
            instructions="""Greet the user and offer your assistance.""",
            allow_interruptions=True,
        )


server = AgentServer()

@server.rtc_session(agent_name="test-ai")
async def entrypoint(ctx: JobContext):
    session = AgentSession(
        llm=inference.DuplexModel(
            model="openai/gpt-live-1",
            voice="marin",
        ),
    )

    await session.start(
        agent=DefaultAgent(),
        room=ctx.room,
        room_options=room_io.RoomOptions(
            audio_input=room_io.AudioInputOptions(
                noise_cancellation=ai_coustics.audio_enhancement(
                    model=ai_coustics.EnhancerModel.QUAIL_VF_S,
                ),
            ),
        ),
    )


if __name__ == "__main__":
    cli.run_app(server)
