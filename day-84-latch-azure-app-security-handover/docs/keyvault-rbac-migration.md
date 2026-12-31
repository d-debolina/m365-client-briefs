# Key Vault: access policies → Azure RBAC (test vault first)

Checked on Microsoft Learn, 31 Dec 2026. Both models are supported; Azure RBAC is recommended and is the default for **new** vaults created with control-plane API `2026-02-01` or later. Existing vaults keep their model until you change `enableRbacAuthorization`.

You need `Microsoft.KeyVault/vaults/write` **and** `Microsoft.Authorization/roleAssignments/write` (for example Owner, or Key Vault Contributor + User Access Administrator).

```bash
# 1. Inventory (keep this export: it is your rollback record)
az keyvault show -n kv-contoso-programs -g rg-contoso-programs --query properties.accessPolicies > policies-before.json

# 2. Create the role assignments FIRST (from out/rbac-plan.csv)
VAULT_ID=$(az keyvault show -n kv-contoso-programs -g rg-contoso-programs --query id -o tsv)
az role assignment create --role "Key Vault Secrets User"    --assignee-object-id <app-MI-objectId>  --assignee-principal-type ServicePrincipal --scope $VAULT_ID
az role assignment create --role "Key Vault Secrets User"    --assignee-object-id <func-MI-objectId> --assignee-principal-type ServicePrincipal --scope $VAULT_ID
az role assignment create --role "Key Vault Secrets Officer" --assignee-object-id <deploy-SP-objectId> --assignee-principal-type ServicePrincipal --scope $VAULT_ID
az role assignment create --role "Key Vault Secrets Officer" --assignee <owner-upn> --scope $VAULT_ID
# The former developer gets nothing.

# 3. Wait a few minutes for role assignments to propagate, then switch the model
az keyvault update -n kv-contoso-programs -g rg-contoso-programs --enable-rbac-authorization true

# 4. Validate: restart the app (forces Key Vault references to refetch), check the
#    Key Vault reference status in App Service → Environment variables, run the smoke tests.
```

Also update any IaC/scripts that create or update the vault to a current **stable** control-plane API version (Learn lists `2026-05-15` as the latest stable). Only selected **preview** versions are being retired (first batch 28 Feb 2027); stable-version retirement was postponed.
