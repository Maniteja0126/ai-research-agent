from agents.research_agent import ResearchAgent

def main():
    agent = ResearchAgent()

    print("\n Research Agent Ready!")
    print("\n Type a topic to research, or 'quit' to exit. \n" )

    while True:
        topic = input("Enter reseach topic : ").strip()

        if topic.lower() in ["quit" , "exit" , "q"]:
            print("Bye!")
            break
        
        if not topic:
            print("Please enter a topic to research. \n")
            continue

        print(f"\n Researching: '{topic}' ... \n")
        report = agent.run(topic)

        print("\n" + "="*60)
        print(report)
        print("="*60 + "\n")

if __name__ == "__main__":
    main()
