from testops_copilot.case_models import AllureMetadata, ParameterSet, TestCaseTemplate
from testops_copilot.templates import render_test_case


def test_render_template_includes_aaa_and_allure_decorators():
    metadata = AllureMetadata(
        title="compute_disk_creation",
        severity="critical",
        epic="Compute",
        feature="Disks",
        story="Create disk",
        tags=["api", "smoke"],
        description="Ensure disk creation endpoint works",
        parameters={"disk_size": "Size of the disk in GiB"},
    )
    template = TestCaseTemplate(
        name="compute_disk_creation",
        arrange="payload = {'size': 100}",
        act="response = client.post('/disks', json=payload)",
        assert_section="assert response.status_code == 201",
        expected_result="Disk is created and returned",
        metadata=metadata,
        parametrization=ParameterSet(
            arguments=["disk_size"],
            values=[[50], [100]],
            ids=["small", "medium"],
        ),
        markers=["api"],
    )

    rendered = render_test_case(template)

    assert "@allure.severity(allure.severity_level.critical)" in rendered
    assert "@pytest.mark.api" in rendered
    assert "@pytest.mark.parametrize('disk_size', [50, 100], ids=['small', 'medium'])" in rendered
    assert "with allure.step('Arrange')" in rendered
    assert "with allure.step('Act')" in rendered
    assert "with allure.step('Assert')" in rendered
    assert "def test_compute_disk_creation(disk_size):" in rendered
