import argparse
from router import classify_intent, route_and_respond

TEST_MESSAGES = [
    "how do i sort a list of objects in python?",
    "explain this sql query for me",
    "This paragraph sounds awkward, can you help me fix it?",
    "I'm preparing for a job interview, any tips?",
    "what's the average of these numbers: 12, 45, 23, 67, 34",
    "Help me make this better.",
    "I need to write a function that takes a user id and returns their profile, but also i need help with my resume.",
    "hey",
    "Can you write me a poem about clouds?",
    "Rewrite this sentence to be more professional.",
    "I'm not sure what to do with my career.",
    "what is a pivot table",
    "fxi thsi bug pls: for i in range(10) print(i)",
    "How do I structure a cover letter?",
    "My boss says my writing is too verbose."
]

def run_tests():
    print("Running automated tests...\n")
    for i, msg in enumerate(TEST_MESSAGES):
        print(f"[{i+1}/{len(TEST_MESSAGES)}] User Message: '{msg}'")
        intent_data = classify_intent(msg)
        print(f"      Intent: {intent_data.get('intent')} | Confidence: {intent_data.get('confidence')}")
        
        response = route_and_respond(msg, intent_data)
        print(f"      Response preview: {response[:100]}...\n")
    print("Testing complete. Check route_log.jsonl for detailed logs.")

def main():
    parser = argparse.ArgumentParser(description="Prompt Routing Service CLI")
    parser.add_argument("--test", action="store_true", help="Run the predefined 15 test messages")
    parser.add_argument("--message", type=str, help="Single message to test interactively")
    
    args = parser.parse_args()
    
    if args.test:
        run_tests()
    elif args.message:
        print(f"User Message: '{args.message}'")
        intent_data = classify_intent(args.message)
        print(f"Classified Intent: {intent_data}")
        response = route_and_respond(args.message, intent_data)
        print(f"\nResponse:\n{response}")
    else:
        print("Interactive Mode (type 'exit' or 'quit' to stop)\n")
        while True:
            try:
                user_msg = input("You: ")
                if user_msg.lower() in ["exit", "quit"]:
                    break
                if not user_msg.strip():
                    continue
                
                intent_data = classify_intent(user_msg)
                print(f"[Intent: {intent_data.get('intent')}, Conf: {intent_data.get('confidence')}]")
                response = route_and_respond(user_msg, intent_data)
                print(f"\nAssistant:\n{response}\n")
            except (KeyboardInterrupt, EOFError):
                break
        print("\nExiting.")

if __name__ == "__main__":
    main()
