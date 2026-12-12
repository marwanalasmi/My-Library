import { Component, onWillStart, proxy, useProps } from "@odoo/owl";
import { registry } from "@web/core/registry";
import { useService } from "@web/core/utils/hooks";
import { standardActionServiceProps } from "@web/webclient/actions/action_plugin";

export class HospitalDashboard extends Component {
    static template = "hospital.Dashboard";
    props = useProps(standardActionServiceProps);

    setup() {
        this.orm = useService("orm");
        this.action = useService("action");
        this.state = proxy({ states: [], doctors: [] });
        onWillStart(() => this.load());
    }

    async load() {
        const data = await this.orm.call("hospital.appointment", "get_dashboard_data", [], {});
        Object.assign(this.state, data);
    }

    openTodayAppointments() {
        this.action.doAction("hospital.hospital_appointment_action", {
            additionalContext: { search_default_filter_today: 1 },
        });
    }
}

registry.category("actions").add("hospital.dashboard", HospitalDashboard);
