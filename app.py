import uuid
from langgraph.types import Command
from graph import graph


def run_app():
    print("=" * 68)
    print("  CarePlus Multi-Speciality Clinic - Appointment & Reception CLI")
    print("=" * 68)
    print("Example: 'I am Ravi, 9876543210, dermatologist for tomorrow at 10:00 AM'")
    print("Type 'quit' or 'exit' to stop.\n")

    while True:
        try:
            msg = input("\nPatient (or 'quit'): ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nExiting session.")
            break

        if not msg:
            continue
        if msg.lower() in ("quit", "exit"):
            print("Session ended. Wishing you good health!")
            break

        # Generate a distinct thread_id per patient appointment request
        thread_id = str(uuid.uuid4())
        config = {"configurable": {"thread_id": thread_id}}

        try:
            result = graph.invoke({"message": msg}, config)

            # Check if execution paused at the human-in-the-loop reception approval gate
            if "__interrupt__" in result:
                interrupt_val = result["__interrupt__"][0].value
                booking = interrupt_val.get("booking", {})

                print("\n" + "-" * 54)
                print(" [CLINIC RECEPTION APPROVAL REQUEST]")
                print(f" Patient    : {booking.get('patient_name')}")
                print(f" Contact    : {booking.get('contact_number')}")
                print(f" Doctor     : {booking.get('doctor_name')} ({booking.get('speciality')})")
                print(f" Date/Time  : {booking.get('date')} at {booking.get('time_slot')}")
                print(f" Urgent     : {booking.get('urgent')}")
                print(f" Fee        : Rs {booking.get('fee')}")
                print("-" * 54)

                answer = input("RECEPTION: Approve this appointment? (yes / no): ").strip()
                result = graph.invoke(Command(resume=answer), config)

            print("\nAgent:", result.get("reply", "No reply generated."))

        except Exception as e:
            print(
                "\nAgent: Sorry, I couldn't process that request. Please share your name, "
                "10-digit contact number, doctor/speciality, preferred date, and time."
            )
            print(f"       (Validation note: {e})")


if __name__ == "__main__":
    run_app()
