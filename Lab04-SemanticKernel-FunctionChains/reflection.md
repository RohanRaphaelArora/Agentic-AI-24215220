# Learning reflection

### Responses

**Why did you choose this application?** I chose student performance because marks are familiar and the steps from cleaning to summary are easy to check.

**What is Semantic Kernel’s role?** It registers the decorated Python methods as a plugin and invokes them in a managed sequence.

**What functions did you develop, and how are they connected?** `load_data` reads the CSV; `clean_data` receives its records; `calculate_metrics` receives the cleaned data; and `generate_summary` receives the metrics.

**How does the service wrapper manage execution?** It creates a Kernel, registers the plugin, invokes each function with the prior output, and returns the intermediate steps and final report.

**How does chaining help?** Each step can be reused and checked separately, and the output from one step becomes the next step’s input.

**What challenge did you encounter, and how did you resolve it?** Semantic Kernel wraps errors raised inside plugin calls. I updated the wrapper to find and return the original validation error so the user sees a clear reason for rejection.

**How would you extend the application?** I could support multiple learner files, generate charts, compare results across terms, or add an optional language-model explanation after reviewing privacy and accuracy.

### Reflection (draft, 150–200 words; personalize before submitting)

I chose student marks because they are familiar data and make it easy to see each step in a workflow. The sample file has four complete marks and one missing mark. The chain loaded all five rows, removed the incomplete one, and calculated the results from the four remaining marks. The mean was 76.25, and Statistics was the weakest subject. I also calculated the mean manually and got the same result, which helped me check that the chain passed the right data between functions. Semantic Kernel registers the Python methods as a plugin and lets the service wrapper call them in order. One issue I found was that Semantic Kernel wraps errors raised inside a plugin. I changed the wrapper so invalid marks are reported as a clear validation message. The tests now cover the complete chain, individual functions, missing values, and incorrect input. I learned that function chaining can automate routine data work while still letting me inspect intermediate results. This project does not use an LLM or make decisions about students. In a future version, I would add charts or compare results over time, while keeping student data private and treating the categories only as study guidance.
