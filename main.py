from agent.supervisor import supervisor_agent
import os
import sys
from dotenv import load_dotenv

# Load variables from the local .env file, such as NEBIUS_API_KEY.
load_dotenv()

# Send execution traces to LangSmith for debugging and monitoring.
os.environ["LANGCHAIN_TRACING_V2"] = "true"
os.environ["LANGCHAIN_PROJECT"] = "autonomous-cognitive-engine"


def _get_user_task() -> str:
    """Return a task from the command line, or ask the user for one."""
    if len(sys.argv) > 1:
        return " ".join(sys.argv[1:]).strip()
    return input("Enter a complex task: ").strip()


def _save_results(files: dict[str, str], output_dir: str = "output") -> None:
    """Write all in-memory generated files to the output folder."""
    os.makedirs(output_dir, exist_ok=True)
    for filename, content in files.items():
        filepath = os.path.join(output_dir, filename)
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(content)


def main():
    # The API key is required because the supervisor calls a Nebius-hosted model.
    if not os.environ.get("NEBIUS_API_KEY"):
        print("ERROR: NEBIUS_API_KEY not found in environment.")
        print("Please create a .env file with your API keys.")
        print("See .env.example for the required format.")
        return
    
    user_task = _get_user_task()

    if not user_task:
        print("No task provided. Exiting.")
        return

    try:
        # The supervisor owns the complete Plan -> Execute -> Synthesize workflow.
        final_state = supervisor_agent(user_task)

        # Show this run's answer before asking whether to persist its files.
        print("\nFinal answer:\n")
        print(final_state["final_output"])

        print("\nGenerated files:")
        for filename in sorted(final_state["files"].keys()):
            print(f"- {filename}")

        # Generated files are kept in memory until the user chooses to save them.
        save = input("\nSave results to disk? (y/n): ").strip().lower()
        if save == "y":
            _save_results(final_state["files"])
            print("Results saved to output/")
        else:
            print("Results were not saved; existing files in output/ were not changed.")

    except KeyboardInterrupt:
        print("\nTask interrupted by user.")
    except Exception as e:
        print(f"\nERROR: {str(e)}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()