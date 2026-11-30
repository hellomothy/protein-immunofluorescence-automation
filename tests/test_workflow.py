from protocols.immunofluorescence import build_simulation


def test_complete_simulated_workflow():
    workflow, state = build_simulation()
    workflow.preflight()
    workflow.confirm_fixed_samples_loaded()
    for cycle in range(1, workflow.config.cycles+1):
        workflow.run_cycle(cycle)
    workflow.finish()
    assert state.checkpoint == "FINISH"
    assert "CONFIRM_FIXED_SAMPLES" in state.completed_steps
