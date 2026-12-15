
from ai_engine import get_ai_response

try:
    answer = get_ai_response("Introduce yourself in two short sentences.")
    print("\nAskBot says:")
    print(answer)

except Exception as error:
    print("\nSomething went wrong:")
    print(error)
