import json
from thefuzz import process
import logging

# --- New: Setup logging ---
# This will create a file called 'unrecognized_inputs.log' in your project folder.
logging.basicConfig(filename='unrecognized_inputs.log', 
                    level=logging.INFO, 
                    format='%(asctime)s - %(message)s')

class SymptomCheckerBot:
    def __init__(self, knowledge_base_path):
        """Loads the knowledge base and prepares keywords for fuzzy matching."""
        with open(knowledge_base_path, 'r') as f:
            self.knowledge = json.load(f)
        
        self.keyword_map = {}
        for symptom_key, symptom_data in self.knowledge['symptom_groups'].items():
            for keyword in symptom_data['keywords']:
                self.keyword_map[keyword] = symptom_key
        self.all_keywords = list(self.keyword_map.keys())

    def start_chat(self):
        """Initiates and runs a continuous chatbot conversation."""
        print("Hello! I am Synapse Helper, an AI assistant.")
        print("🛑 IMPORTANT: I am not a medical professional. This tool is for informational purposes only.")
        # --- New: Add a notice about logging for transparency ---
        print("To help improve my responses, unrecognized symptoms may be logged for developer review.")
        print("Please consult a doctor for any health concerns. You can say 'stop' at any time to end the conversation.\n")
        
        symptom_summary = []
        imaging_reasons = []
        max_severity = 0
        
        while True:
            user_input = input("Please describe a symptom you are experiencing, or say 'stop' to finish: ").lower()

            if 'stop' in user_input:
                break
            
            summary_point, symptom_data = self.handle_input(user_input)
            if summary_point:
                symptom_summary.append(summary_point)
                
                current_severity = symptom_data.get("severity_score", 0)
                if current_severity > max_severity:
                    max_severity = current_severity

                if "imaging_reason" in symptom_data:
                    reason = symptom_data["imaging_reason"]
                    if reason not in imaging_reasons:
                        imaging_reasons.append(reason)
            
            print("\n--------------------------------------------------")
        
        self.print_summary(symptom_summary, imaging_reasons, max_severity)

    def handle_input(self, text):
        """Finds the best matching symptom using fuzzy matching and logs failures."""
        SIMILARITY_THRESHOLD = 80
        match = process.extractOne(text, self.all_keywords)

        if match and match[1] >= SIMILARITY_THRESHOLD:
            # (This part is the same as before)
            found_keyword = match[0]
            found_symptom_key = self.keyword_map[found_keyword]
            symptom_data = self.knowledge['symptom_groups'][found_symptom_key]
            
            print(f"\nI understand you mentioned something about '{found_keyword}'. Let's go over a few details.")
            user_answers = []
            for question in symptom_data['follow_up_questions']:
                answer = input(f"🤖 {question}\n> ")
                user_answers.append(answer)
            
            print(f"\n🤖 Thank you for sharing. {symptom_data['information']}")
            
            symptom_title = found_symptom_key.replace('_symptoms', '').replace('_', ' ').title()
            summary_details = ", ".join(user_answers)
            summary_point = f"Regarding {symptom_title}: You mentioned details like '{summary_details}'."
            
            return summary_point, symptom_data
        else:
            # --- New: Log the unrecognized input ---
            logging.info(f"Unrecognized input: '{text}'")
            print(f"\n🤖 {self.knowledge['default_response']}")
            return None, None

    def print_summary(self, summary_list, imaging_reasons, max_severity):
        """Prints the final summary and a tiered recommendation."""
        # (This function is the same as before)
        print("\n======================= Conversation Summary =======================")
        if not summary_list:
            print("No specific symptoms were discussed.")
        else:
            print("Here is a summary of the symptoms you've described:")
            for item in summary_list:
                print(f"- {item}")
        
        print("\n*** Final Recommendation ***")
        if max_severity >= 3:
            print("Based on the serious nature of the symptoms discussed, it is strongly recommended that you contact a medical professional promptly.")
            print("To properly diagnose such symptoms, doctors often require a detailed view of the brain, which is why an MRI is a very common and critical next step.")
        elif max_severity == 2:
            print("Given the symptoms described, it would be wise to schedule an appointment with your doctor soon to have a thorough evaluation.")
        elif max_severity == 1:
            print("For the symptoms discussed, consider bringing them up with your doctor at your next routine check-up for guidance.")
        else:
            print("Please remember to always consult a healthcare professional for any medical concerns.")

        print("\nThank you for using Synapse Helper.")
        print("====================================================================")

# --- This part runs the bot when you execute the script ---
if __name__ == "__main__":
    bot = SymptomCheckerBot(knowledge_base_path='knowledge_base.json')
    bot.start_chat()