from google.genai import types

from main import client

MODEL = "gemini-3.5-flash-lite"

students = {
    "Aysel": [85, 90, 80],
    "Ali": [70, 75, 80],
}


def get_student_average(name: str) -> float:
    grades = students.get(name)

    if not grades:
        raise ValueError(f"Student not found: {name}")

    return sum(grades) / len(grades)


TOOLS = {
    "get_student_average": get_student_average,
}


student_tool = types.Tool(
    function_declarations=[
        types.FunctionDeclaration(
            name="get_student_average",
            description=(
                "Get the average grade of a registered student. "
                "Use this tool when the user asks about a student's "
                "average grade."
            ),
            parameters=types.Schema(
                type=types.Type.OBJECT,
                properties={
                    "name": types.Schema(
                        type=types.Type.STRING,
                        description="The student's full name.",
                    )
                },
                required=["name"],
            ),
        )
    ]
)


def ask_gemini(prompt: str):
    contents = [
        types.Content(
            role="user",
            parts=[types.Part(text=prompt)],
        )
    ]

    tool_calls_count = 0
    max_steps = 5

    while tool_calls_count < max_steps:
        response = client.models.generate_content(
            model=MODEL,
            contents=contents,
            config=types.GenerateContentConfig(
                tools=[student_tool],
                temperature=0.0,
                max_output_tokens=300,
            ),
        )

        candidate = response.candidates[0]
        contents.append(candidate.content)

        function_calls = [
            part.function_call for part in candidate.content.parts if part.function_call
        ]

        if not function_calls:
            print("\n========== FINAL ANSWER ==========")
            print(response.text)
            break

        function_responses = []

        for call in function_calls:
            print(f"\nCalling tool: {call.name}")
            print("Arguments:", dict(call.args))

            function = TOOLS[call.name]
            result = function(**dict(call.args))

            print("Result:", result)

            function_responses.append(
                types.Part.from_function_response(
                    name=call.name,
                    response={"result": result},
                )
            )

            tool_calls_count += 1

        contents.append(
            types.Content(
                role="user",
                parts=function_responses,
            )
        )

    else:
        print("Maximum tool calling steps reached.")

    print("\nTotal tool calls:", tool_calls_count)


if __name__ == "__main__":
    ask_gemini("Compare Ali and Aysel based on their average grades.")
