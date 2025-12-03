import json
import os

notebook_path = r"e:\5-Day-AI-Agents-Intensive-Course-with-Google\Top_projet\consolidated_agent.ipynb"

new_cell_source = [
    "# --- NEW: Asynchronous Session with Human-in-the-Loop ---\n",
    "import asyncio\n",
    "import nest_asyncio\n",
    "nest_asyncio.apply()\n",
    "\n",
    "# Global event for approval\n",
    "approval_event = asyncio.Event()\n",
    "approval_status = {\"approved\": False}\n",
    "\n",
    "def on_approve(b):\n",
    "    approval_status[\"approved\"] = True\n",
    "    approval_event.set()\n",
    "\n",
    "def on_reject(b):\n",
    "    approval_status[\"approved\"] = False\n",
    "    approval_event.set()\n",
    "\n",
    "async def publish_post_with_approval_tool(platform: str, text: str, image_path: str) -> str:\n",
    "    \"\"\"\n",
    "    Publishes content BUT waits for human approval first (Human-in-the-Loop).\n",
    "    \"\"\"\n",
    "    # 1. Display the Approval UI\n",
    "    print(f\"\\n--- ✋ HUMAN VALIDATION REQUIRED ({platform}) ---\")\n",
    "    print(f\"Text: {text}\")\n",
    "    print(f\"Image: {image_path}\")\n",
    "    \n",
    "    btn_approve = widgets.Button(description=\"✅ Approve & Publish\", button_style='success')\n",
    "    btn_reject = widgets.Button(description=\"❌ Reject\", button_style='danger')\n",
    "    \n",
    "    btn_approve.on_click(on_approve)\n",
    "    btn_reject.on_click(on_reject)\n",
    "    \n",
    "    display(widgets.HBox([btn_approve, btn_reject]))\n",
    "    \n",
    "    # 2. Wait for User Action\n",
    "    approval_event.clear()\n",
    "    await approval_event.wait()\n",
    "    \n",
    "    # 3. Process Result\n",
    "    if approval_status[\"approved\"]:\n",
    "        print(\">> User APPROVED publication.\")\n",
    "        # Call the original (simulated) publication logic\n",
    "        return publish_post_tool(platform, text, image_path)\n",
    "    else:\n",
    "        print(\">> User REJECTED publication.\")\n",
    "        return json.dumps({\n",
    "            \"status\": \"rejected\",\n",
    "            \"reason\": \"User denied publication during Human-in-the-Loop check.\"\n",
    "        })\n",
    "\n",
    "# Update the PublicationAgent to use the Async Tool\n",
    "# Note: We need to patch the agent's tool list. \n",
    "# Since AgentTools wraps the agent, we need to ensure the agent instance uses this new tool.\n",
    "PublicationAgent.tools = [publish_post_with_approval_tool, notify_slack_tool]\n",
    "\n",
    "async def run_session(agent, session_id, user_input):\n",
    "    \"\"\"\n",
    "    Asynchronous session runner that supports Human-in-the-Loop tools.\n",
    "    \"\"\"\n",
    "    print(f\"\\n--- Starting Async Session ({session_id}) ---\")\n",
    "    \n",
    "    # 0. SECURITY CHECK\n",
    "    is_safe, reason = SecurityGuard.check_input(user_input)\n",
    "    if not is_safe:\n",
    "        return f\"!!! BLOCKED BY SECURITY GUARD !!!\\nReason: {reason}\"\n",
    "\n",
    "    # 1. Load History & Context\n",
    "    history = session_manager.get_history(session_id)\n",
    "    best_examples = session_manager.get_best_examples(limit=1)\n",
    "    \n",
    "    prompt_parts = []\n",
    "    if best_examples:\n",
    "        prompt_parts.append(\"*** LEARNING FROM SUCCESS ***\\n\" + best_examples[0] + \"\\n***************************\\n\")\n",
    "    \n",
    "    prompt_parts.append(f\"User Input: {user_input}\")\n",
    "    full_prompt = \"\\n\".join(prompt_parts)\n",
    "    \n",
    "    # 2. Run Agent (Async Wrapper)\n",
    "    try:\n",
    "        # We use the agent's run method. \n",
    "        # Since we applied nest_asyncio, we hope the agent can handle the async tool call if it awaits it.\n",
    "        # If the agent is purely sync, it might just return the coroutine object from the tool.\n",
    "        # In that case, we might need to inspect the result.\n",
    "        \n",
    "        response = agent.run(full_prompt) \n",
    "        \n",
    "        if asyncio.iscoroutine(response):\n",
    "             response = await response\n",
    "        \n",
    "        agent_response_text = response.text\n",
    "        \n",
    "        # 3. Save to Memory\n",
    "        session_manager.add_message(session_id, \"user\", user_input)\n",
    "        session_manager.add_message(session_id, \"assistant\", agent_response_text)\n",
    "        \n",
    "        return agent_response_text\n",
    "        \n",
    "    except Exception as e:\n",
    "        logger.error(f\"Session Error: {e}\")\n",
    "        return f\"Error during session: {e}\"\n"
]

new_cell = {
    "cell_type": "code",
    "execution_count": None,
    "metadata": {},
    "outputs": [],
    "source": new_cell_source
}

with open(notebook_path, 'r', encoding='utf-8') as f:
    nb = json.load(f)

# Find the index of the dashboard cell
insert_index = -1
for i, cell in enumerate(nb['cells']):
    if cell['cell_type'] == 'code' and "# 8. UI Dashboard" in "".join(cell['source']):
        insert_index = i
        break

if insert_index != -1:
    nb['cells'].insert(insert_index, new_cell)
    print(f"Inserted new cell at index {insert_index}")
else:
    # Append if not found
    nb['cells'].append(new_cell)
    print("Appended new cell at the end")

with open(notebook_path, 'w', encoding='utf-8') as f:
    json.dump(nb, f, indent=4)

print("Notebook updated successfully.")
