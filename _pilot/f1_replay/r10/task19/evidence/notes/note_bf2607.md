# Splunk — multi-tenancy implementation detail (RBAC/index + SOAR on-prem tenants)

## Metadata
- **Note ID**: `bf2607`
- **Task ID**: `T4`
- **Tags**: `splunk`, `multi-tenancy`, `rbac`, `soar`, `deployment-dependent`
- **Quality Score**: 80/100
- **Created**: 2026-11-26T04:56:42

## Content
**Refinement of Splunk multi-tenancy (early-2022 state).**

Splunk Enterprise does NOT ship a single global "native multi-tenant" toggle in core Enterprise as of early 2022. Multi-tenancy is implemented through:
- **RBAC + index-level permissions**: Citrix uberAgent official practice guide states "Splunk provides appropriate RBAC controls, fully supporting multi-tenancy," implemented by giving different tenants/users access to specific indexes (customer-specific indexes). This is the standard service-provider/MSSP approach in Splunk Enterprise and Splunk Cloud.
- **Splunk SOAR / Phantom** DOES have a first-class native multi-tenancy feature ("Enable multi-tenancy to allow one security team to manage multiple independent customers while segregating their customers' assets and data"), but it is supported ONLY for on-premises deployments of Splunk SOAR (per help.splunk.com REST Tenant doc), and Community License allows only one tenant. Default system tenant id=0.
- Service-provider editions historically offered tenant constructs (e.g., SPLUNKS-style hosting), but these are edition/deployment-specific rather than a universal core feature.

CONCLUSION for matrix: Splunk multi-tenancy = YES but deployment/edition-dependent (RBAC + index separation in Enterprise/Cloud; native tenant feature confined to SOAR on-prem). Not a blanket native capability across all Splunk products.

## Summary
Splunk multi-tenancy is deployment/edition-dependent: RBAC + per-index permissions in Enterprise/Cloud, and a native tenant feature limited to on-prem Splunk SOAR/Phantom.

## Sources
- [primary] https://docs.citrix.com/us/en/uberagent/current-release/advanced-topics/multi-tenancy.html
- [official] https://help.splunk.com/en/splunk-soar/soar-on-premises/rest-api-reference/8.7.0/multi-tenancy-endpoints
- [official] https://docs.splunk.com/Documentation/Phantom/4.10.7/Admin/MultiTenancy
