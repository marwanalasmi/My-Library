import { Component, useProps } from "@odoo/owl";
import { registry } from "@web/core/registry";
import { standardFieldProps } from "@web/views/fields/standard_field_props";

export class BloodTypeField extends Component {
    static template = "hospital.BloodTypeField";
    props = useProps(standardFieldProps);

    get value() {
        return this.props.record.data[this.props.name];
    }

    get isNegative() {
        return Boolean(this.value) && this.value.endsWith("-");
    }
}

registry.category("fields").add("hospital_blood_type", {
    component: BloodTypeField,
    supportedTypes: ["selection"],
});
