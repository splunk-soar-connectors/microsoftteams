# Microsoft Teams

Publisher: Splunk <br>
Connector Version: 3.1.8 <br>
Product Vendor: Microsoft <br>
Product Name: Teams <br>
Minimum Product Version: 7.0.0

This app integrates with Microsoft Teams to support various generic and investigative actions

### Configuration variables

This table lists the configuration variables required to operate Microsoft Teams. These variables are specified when configuring a Teams asset in Splunk SOAR.

VARIABLE | REQUIRED | TYPE | DESCRIPTION
-------- | -------- | ---- | -----------
**client_id** | required | string | Client ID |
**client_secret** | required | password | Client Secret |
**tenant_id** | required | string | Tenant ID |
**timezone** | optional | timezone | Microsoft Teams' timezone |
**scope** | required | string | Scopes to access (space-separated) |

### Supported Actions

[test connectivity](#action-test-connectivity) - test connectivity <br>
[make request](#action-make-request) - Call a Microsoft Graph endpoint with the configured Teams asset auth. <br>
[get admin consent](#action-get-admin-consent) - Get the admin consent for a non-admin user <br>
[list users](#action-list-users) - List all users <br>
[send channel message](#action-send-channel-message) - Send a message to a channel of a group <br>
[ask question](#action-ask-question) - Ask a question in a channel (DEPRECATED) <br>
[list chats](#action-list-chats) - List chats for authenticated user <br>
[send direct message](#action-send-direct-message) - Send a direct message to a user <br>
[send chat message](#action-send-chat-message) - Send a message to specific chat <br>
[list channels](#action-list-channels) - Lists all channels of a group <br>
[list groups](#action-list-groups) - List all Azure Groups <br>
[list teams](#action-list-teams) - List all Microsoft Teams <br>
[create meeting](#action-create-meeting) - Create a microsoft teams meeting <br>
[get channel message](#action-get-channel-message) - Get message in a channel <br>
[get chat message](#action-get-chat-message) - Get message in a chat <br>
[get response message](#action-get-response-message) - Find quote replies to a message in a chat

## action: 'test connectivity'

test connectivity

Type: **test** <br>
Read only: **True**

Basic test for app.

#### Action Parameters

No parameters are required for this action

#### Action Output

DATA PATH | TYPE | CONTAINS | EXAMPLE VALUES
--------- | ---- | -------- | --------------
action_result.status | string | | success failure |
action_result.message | string | | |
summary.total_objects | numeric | | 1 |
summary.total_objects_successful | numeric | | 1 |

## action: 'make request'

Call a Microsoft Graph endpoint with the configured Teams asset auth.

Type: **generic** <br>
Read only: **False**

'make request' action for the app. Used to handle arbitrary HTTP requests with the app's asset

#### Action Parameters

PARAMETER | REQUIRED | DESCRIPTION | TYPE | CONTAINS
--------- | -------- | ----------- | ---- | --------
**http_method** | required | The HTTP method to use for the request. | string | |
**endpoint** | required | Microsoft Graph path starting with /v1.0/ or /beta/. | string | |
**headers** | optional | The headers to send with the request (JSON object). An example is {'Content-Type': 'application/json'} | string | |
**query_parameters** | optional | Parameters to append to the URL (JSON object or query string). An example is ?key=value&key2=value2 | string | |
**body** | optional | The body to send with the request (JSON object). An example is {'key': 'value', 'key2': 'value2'} | string | |
**timeout** | optional | The timeout for the request in seconds. | numeric | |
**verify_ssl** | optional | Whether to verify the SSL certificate. Default is True. | boolean | |

#### Action Output

DATA PATH | TYPE | CONTAINS | EXAMPLE VALUES
--------- | ---- | -------- | --------------
action_result.status | string | | success failure |
action_result.message | string | | |
action_result.parameter.http_method | string | | |
action_result.parameter.endpoint | string | | |
action_result.parameter.headers | string | | |
action_result.parameter.query_parameters | string | | |
action_result.parameter.body | string | | |
action_result.parameter.timeout | numeric | | |
action_result.parameter.verify_ssl | boolean | | |
action_result.data.\*.status_code | numeric | | 200 404 500 |
action_result.data.\*.response_body | string | | {"key": "value"} |
summary.total_objects | numeric | | 1 |
summary.total_objects_successful | numeric | | 1 |

## action: 'get admin consent'

Get the admin consent for a non-admin user

Type: **generic** <br>
Read only: **False**

Action <b>'get admin consent'</b> has to be run by an admin user to provide consent to a non-admin user.

#### Action Parameters

No parameters are required for this action

#### Action Output

DATA PATH | TYPE | CONTAINS | EXAMPLE VALUES
--------- | ---- | -------- | --------------
action_result.status | string | | success failure |
action_result.message | string | | |
summary.total_objects | numeric | | 1 |
summary.total_objects_successful | numeric | | 1 |

## action: 'list users'

List all users

Type: **investigate** <br>
Read only: **True**

#### Action Parameters

No parameters are required for this action

#### Action Output

DATA PATH | TYPE | CONTAINS | EXAMPLE VALUES
--------- | ---- | -------- | --------------
action_result.status | string | | success failure |
action_result.message | string | | |
action_result.data.\*.id | string | | a1a6d0a2-b0f6-46c1-b49e-98a9ddabac09 |
action_result.data.\*.givenName | string | `user name` | User |
action_result.data.\*.surname | string | | User |
action_result.data.\*.mail | string | `email` | test.user@abc.com |
action_result.data.\*.accountEnabled | boolean | | True False |
action_result.data.\*.assignedLicenses.\*.disabledPlans | string | | |
action_result.data.\*.assignedLicenses.\*.skuId | string | | 6fd2c87f-b296-42f0-b197-1e91e994b900 |
action_result.data.\*.assignedPlans.\*.assignedDateTime | string | | 2018-01-24T11:17:21Z |
action_result.data.\*.assignedPlans.\*.capabilityStatus | string | | Enabled |
action_result.data.\*.assignedPlans.\*.service | string | | exchange |
action_result.data.\*.assignedPlans.\*.servicePlanId | string | | efb87545-963c-4e0d-99df-69c6916d9eb0 |
action_result.data.\*.businessPhones.\* | string | | 22211156 |
action_result.data.\*.city | string | | |
action_result.data.\*.companyName | string | | |
action_result.data.\*.country | string | | US |
action_result.data.\*.deletedDateTime | string | | 2018-01-24T11:16:50Z |
action_result.data.\*.department | string | | |
action_result.data.\*.deviceKeys | string | | |
action_result.data.\*.displayName | string | `user name` | Test User |
action_result.data.\*.employeeId | string | | |
action_result.data.\*.imAddresses | string | `email` | test@abc.com |
action_result.data.\*.jobTitle | string | | |
action_result.data.\*.legalAgeGroupClassification | string | | |
action_result.data.\*.mailNickname | string | `user name` | User |
action_result.data.\*.mobilePhone | string | | |
action_result.data.\*.officeLocation | string | | |
action_result.data.\*.onPremisesDomainName | string | `domain` | |
action_result.data.\*.onPremisesExtensionAttributes | string | | |
action_result.data.\*.onPremisesImmutableId | string | | |
action_result.data.\*.onPremisesLastSyncDateTime | string | | 2018-01-24T11:16:50Z |
action_result.data.\*.onPremisesProvisioningErrors | string | | |
action_result.data.\*.onPremisesSamAccountName | string | | |
action_result.data.\*.onPremisesSecurityIdentifier | string | | |
action_result.data.\*.onPremisesSyncEnabled | string | | |
action_result.data.\*.onPremisesUserPrincipalName | string | | |
action_result.data.\*.passwordPolicies | string | | |
action_result.data.\*.passwordProfile | string | | |
action_result.data.\*.postalCode | string | | |
action_result.data.\*.preferredDataLocation | string | | |
action_result.data.\*.preferredLanguage | string | | en |
action_result.data.\*.provisionedPlans.\*.capabilityStatus | string | | Enabled |
action_result.data.\*.provisionedPlans.\*.provisioningStatus | string | | Success |
action_result.data.\*.provisionedPlans.\*.service | string | | exchange |
action_result.data.\*.proxyAddresses | string | | SMTP:test@abc.com |
action_result.data.\*.refreshTokensValidFromDateTime | string | | 2018-01-24T11:16:50Z |
action_result.data.\*.showInAddressList | string | | |
action_result.data.\*.state | string | | |
action_result.data.\*.streetAddress | string | | |
action_result.data.\*.usageLocation | string | | US |
action_result.data.\*.userPrincipalName | string | `email` | test.user@abc.com |
action_result.data.\*.userType | string | | Member |
action_result.summary.total_users | numeric | | |
summary.total_objects | numeric | | 1 |
summary.total_objects_successful | numeric | | 1 |

## action: 'send channel message'

Send a message to a channel of a group

Type: **generic** <br>
Read only: **False**

#### Action Parameters

PARAMETER | REQUIRED | DESCRIPTION | TYPE | CONTAINS
--------- | -------- | ----------- | ---- | --------
**group_id** | required | ID of group | string | `ms teams group id` |
**channel_id** | required | ID of channel | string | `ms teams channel id` |
**message** | required | Message to send (HTML is supported) | string | |

#### Action Output

DATA PATH | TYPE | CONTAINS | EXAMPLE VALUES
--------- | ---- | -------- | --------------
action_result.status | string | | success failure |
action_result.message | string | | |
action_result.parameter.group_id | string | `ms teams group id` | |
action_result.parameter.channel_id | string | `ms teams channel id` | |
action_result.parameter.message | string | | |
action_result.data.\*.id | string | | 1517826451101 |
action_result.data.\*.odata.type | string | | #microsoft.graph.teamworkUserIdentity |
action_result.data.\*.body.content | string | | test message |
action_result.data.\*.body.contentType | string | | text |
action_result.data.\*.createdDateTime | string | | 2021-03-12T06:02:01.352Z |
action_result.data.\*.deletedDateTime | string | | |
action_result.data.\*.etag | string | | 1615528921352 |
action_result.data.\*.from.application | string | | |
action_result.data.\*.from.conversation | string | | |
action_result.data.\*.from.device | string | | |
action_result.data.\*.from.user.displayName | string | | Test User |
action_result.data.\*.from.user.id | string | | hu45nfhf-df19-47a1-8e8c-fcd234cb5f6f |
action_result.data.\*.from.user.userIdentityType | string | | aadUser |
action_result.data.\*.from.user.tenantId | string | | 149y9r6d-819d-4b6d-b7ef-1c0a827792970f4f0 |
action_result.data.\*.from.user.odata.type | string | | #microsoft.graph.teamworkUserIdentity |
action_result.data.\*.importance | string | | normal |
action_result.data.\*.lastEditedDateTime | string | | |
action_result.data.\*.lastModifiedDateTime | string | | 2021-03-12T06:02:01.352Z |
action_result.data.\*.locale | string | | |
action_result.data.\*.messageType | string | | message |
action_result.data.\*.policyViolation | string | | |
action_result.data.\*.replyToId | string | | |
action_result.data.\*.chatId | string | | |
action_result.data.\*.eventDetail | string | | |
action_result.data.\*.channelIdentity.teamId | string | | hfyr6hdhyr6s-d42a-452b-9155-379764077e25 |
action_result.data.\*.channelIdentity.channelId | string | | 19:391631e7f5984005811c658217ea8f23@thread.tacv2 |
action_result.data.\*.subject | string | | |
action_result.data.\*.summary | string | | |
action_result.data.\*.webUrl | string | | |
summary.total_objects | numeric | | 1 |
summary.total_objects_successful | numeric | | 1 |

## action: 'ask question'

Ask a question in a channel (DEPRECATED)

Type: **generic** <br>
Read only: **False**

#### Action Parameters

PARAMETER | REQUIRED | DESCRIPTION | TYPE | CONTAINS
--------- | -------- | ----------- | ---- | --------
**group_id** | required | ID of group | string | `ms teams group id` |
**channel_id** | required | ID of channel | string | `ms teams channel id` |
**message** | required | Question text (Markdown is supported) | string | |
**choices** | optional | Comma-separated list of possible answers (leave blank for a short-answer question) | string | |

#### Action Output

DATA PATH | TYPE | CONTAINS | EXAMPLE VALUES
--------- | ---- | -------- | --------------
action_result.status | string | | success failure |
action_result.message | string | | |
action_result.parameter.group_id | string | `ms teams group id` | |
action_result.parameter.channel_id | string | `ms teams channel id` | |
action_result.parameter.message | string | | |
action_result.parameter.choices | string | | |
action_result.data.\*.answer | string | | Green |
action_result.data.\*.answered_by | string | | John Smith |
summary.total_objects | numeric | | 1 |
summary.total_objects_successful | numeric | | 1 |

## action: 'list chats'

List chats for authenticated user

Type: **investigate** <br>
Read only: **True**

#### Action Parameters

PARAMETER | REQUIRED | DESCRIPTION | TYPE | CONTAINS
--------- | -------- | ----------- | ---- | --------
**user** | optional | Filter chats containing specific user (by email or user id) | string | |
**chat_type** | optional | Filter chats by type | string | |

#### Action Output

DATA PATH | TYPE | CONTAINS | EXAMPLE VALUES
--------- | ---- | -------- | --------------
action_result.status | string | | success failure |
action_result.message | string | | |
action_result.parameter.user | string | | |
action_result.parameter.chat_type | string | | |
action_result.data.\*.id | string | `ms teams chat id` | |
action_result.data.\*.topic | string | | |
action_result.data.\*.createdDateTime | string | | |
action_result.data.\*.chatType | string | | |
action_result.data.\*.lastUpdatedDateTime | string | | |
action_result.data.\*.webUrl | string | `url` | |
action_result.data.\*.tenantId | string | | |
action_result.data.\*.viewpoint.isHidden | boolean | | True False |
action_result.data.\*.viewpoint.lastMessageReadDateTime | string | | |
action_result.data.\*.onlineMeetingInfo.joinWebUrl | string | `url` | |
action_result.data.\*.onlineMeetingInfo.conferenceId | string | | |
action_result.data.\*.onlineMeetingInfo.joinUrl | string | `url` | |
action_result.data.\*.onlineMeetingInfo.phones | string | | |
action_result.data.\*.onlineMeetingInfo.quickDial | string | | |
action_result.data.\*.onlineMeetingInfo.tollFreeNumbers | string | | |
action_result.data.\*.onlineMeetingInfo.tollNumber | string | | |
action_result.summary.total_chats | numeric | | |
summary.total_objects | numeric | | 1 |
summary.total_objects_successful | numeric | | 1 |

## action: 'send direct message'

Send a direct message to a user

Type: **generic** <br>
Read only: **False**

#### Action Parameters

PARAMETER | REQUIRED | DESCRIPTION | TYPE | CONTAINS
--------- | -------- | ----------- | ---- | --------
**user_id** | required | ID of the user to send direct message to | string | `ms teams user id` |
**message** | required | Message content to send | string | |

#### Action Output

DATA PATH | TYPE | CONTAINS | EXAMPLE VALUES
--------- | ---- | -------- | --------------
action_result.status | string | | success failure |
action_result.message | string | | |
action_result.parameter.user_id | string | `ms teams user id` | |
action_result.parameter.message | string | | |
action_result.data.\*.id | string | `ms teams message id` | |
action_result.data.\*.chatId | string | `ms teams chat id` | |
action_result.data.\*.createdDateTime | string | | |
action_result.data.\*.deletedDateTime | string | | |
action_result.data.\*.lastModifiedDateTime | string | | |
action_result.data.\*.lastEditedDateTime | string | | |
action_result.data.\*.etag | string | | |
action_result.data.\*.importance | string | | |
action_result.data.\*.locale | string | | |
action_result.data.\*.messageType | string | | |
action_result.data.\*.replyToId | string | `ms teams message id` | |
action_result.data.\*.subject | string | | |
action_result.data.\*.summary | string | | |
action_result.data.\*.webUrl | string | `url` | |
action_result.data.\*.from.user.id | string | `ms teams user id` | |
action_result.data.\*.from.user.displayName | string | | |
action_result.data.\*.body.content | string | | |
action_result.data.\*.body.contentType | string | | |
action_result.data.\*.attachments.\*.content | string | | |
action_result.data.\*.attachments.\*.contentType | string | | |
action_result.data.\*.attachments.\*.contentUrl | string | `url` | |
action_result.data.\*.attachments.\*.id | string | `ms teams attachment id` | |
action_result.data.\*.attachments.\*.name | string | | |
action_result.data.\*.attachments.\*.teamsAppId | string | | |
action_result.data.\*.attachments.\*.thumbnailUrl | string | `url` | |
action_result.data.\*.channelIdentity.channelId | string | `ms teams channel id` | |
action_result.data.\*.channelIdentity.teamId | string | `ms teams team id` | |
summary.total_objects | numeric | | 1 |
summary.total_objects_successful | numeric | | 1 |

## action: 'send chat message'

Send a message to specific chat

Type: **generic** <br>
Read only: **False**

#### Action Parameters

PARAMETER | REQUIRED | DESCRIPTION | TYPE | CONTAINS
--------- | -------- | ----------- | ---- | --------
**chat_id** | required | ID of the chat to send message to | string | `ms teams chat id` |
**message** | required | Message content to send | string | |

#### Action Output

DATA PATH | TYPE | CONTAINS | EXAMPLE VALUES
--------- | ---- | -------- | --------------
action_result.status | string | | success failure |
action_result.message | string | | |
action_result.parameter.chat_id | string | `ms teams chat id` | |
action_result.parameter.message | string | | |
action_result.data.\*.id | string | `ms teams message id` | |
action_result.data.\*.chatId | string | `ms teams chat id` | |
action_result.data.\*.createdDateTime | string | | |
action_result.data.\*.deletedDateTime | string | | |
action_result.data.\*.lastModifiedDateTime | string | | |
action_result.data.\*.lastEditedDateTime | string | | |
action_result.data.\*.etag | string | | |
action_result.data.\*.importance | string | | |
action_result.data.\*.locale | string | | |
action_result.data.\*.messageType | string | | |
action_result.data.\*.replyToId | string | `ms teams message id` | |
action_result.data.\*.subject | string | | |
action_result.data.\*.summary | string | | |
action_result.data.\*.webUrl | string | `url` | |
action_result.data.\*.from.user.id | string | `ms teams user id` | |
action_result.data.\*.from.user.displayName | string | | |
action_result.data.\*.body.content | string | | |
action_result.data.\*.body.contentType | string | | |
action_result.data.\*.attachments.\*.content | string | | |
action_result.data.\*.attachments.\*.contentType | string | | |
action_result.data.\*.attachments.\*.contentUrl | string | `url` | |
action_result.data.\*.attachments.\*.id | string | `ms teams attachment id` | |
action_result.data.\*.attachments.\*.name | string | | |
action_result.data.\*.attachments.\*.teamsAppId | string | | |
action_result.data.\*.attachments.\*.thumbnailUrl | string | `url` | |
action_result.data.\*.channelIdentity.channelId | string | `ms teams channel id` | |
action_result.data.\*.channelIdentity.teamId | string | `ms teams team id` | |
summary.total_objects | numeric | | 1 |
summary.total_objects_successful | numeric | | 1 |

## action: 'list channels'

Lists all channels of a group

Type: **investigate** <br>
Read only: **True**

#### Action Parameters

PARAMETER | REQUIRED | DESCRIPTION | TYPE | CONTAINS
--------- | -------- | ----------- | ---- | --------
**group_id** | required | ID of group | string | `ms teams group id` |

#### Action Output

DATA PATH | TYPE | CONTAINS | EXAMPLE VALUES
--------- | ---- | -------- | --------------
action_result.status | string | | success failure |
action_result.message | string | | |
action_result.parameter.group_id | string | `ms teams group id` | |
action_result.data.\*.description | string | | Test team |
action_result.data.\*.displayName | string | | General |
action_result.data.\*.email | string | | |
action_result.data.\*.tenantId | string | | 149y9r6d-819d-4b6d-b7ef-1c0a827792970f4f0 |
action_result.data.\*.isArchived | boolean | | True False |
action_result.data.\*.createdDateTime | string | | 2020-07-13T12:39:21.573Z |
action_result.data.\*.id | string | `ms teams channel id` | 78f4a378-e7d3-49c8-a8a7-645b886752d9 |
action_result.data.\*.isFavoriteByDefault | boolean | | True False |
action_result.data.\*.membershipType | string | | standard |
action_result.data.\*.webUrl | string | | |
action_result.summary.total_channels | numeric | | |
summary.total_objects | numeric | | 1 |
summary.total_objects_successful | numeric | | 1 |

## action: 'list groups'

List all Azure Groups

Type: **investigate** <br>
Read only: **True**

#### Action Parameters

No parameters are required for this action

#### Action Output

DATA PATH | TYPE | CONTAINS | EXAMPLE VALUES
--------- | ---- | -------- | --------------
action_result.status | string | | success failure |
action_result.message | string | | |
action_result.data.\*.id | string | `ms teams group id` | 594101ba-1fde-482d-8e24-3bbab23a3ca8 |
action_result.data.\*.displayName | string | | team2 |
action_result.data.\*.createdDateTime | string | | 2018-01-30T09:43:13Z |
action_result.data.\*.visibility | string | | Private |
action_result.data.\*.classification | string | | classification |
action_result.data.\*.deletedDateTime | string | | 2018-01-30T09:43:13Z |
action_result.data.\*.description | string | | team2 |
action_result.data.\*.uniqueName | string | | |
action_result.data.\*.expirationDateTime | string | | |
action_result.data.\*.groupTypes.\* | string | | DynamicMembership |
action_result.data.\*.isAssignableToRole | boolean | | True False |
action_result.data.\*.mail | string | `email` | team2@test.com |
action_result.data.\*.mailEnabled | boolean | | True False |
action_result.data.\*.mailNickname | string | | team2 |
action_result.data.\*.membershipRule | string | | user.department -eq "Marketing" |
action_result.data.\*.membershipRuleProcessingState | string | | on |
action_result.data.\*.onPremisesDomainName | string | | |
action_result.data.\*.onPremisesLastSyncDateTime | string | | 2018-01-30T09:43:13Z |
action_result.data.\*.onPremisesNetBiosName | string | | |
action_result.data.\*.onPremisesProvisioningErrors.\*.category | string | | |
action_result.data.\*.onPremisesProvisioningErrors.\*.occurredDateTime | string | | |
action_result.data.\*.onPremisesProvisioningErrors.\*.propertyCausingError | string | | |
action_result.data.\*.onPremisesProvisioningErrors.\*.value | string | | |
action_result.data.\*.onPremisesSamAccountName | string | | |
action_result.data.\*.onPremisesSecurityIdentifier | string | | |
action_result.data.\*.onPremisesSyncEnabled | boolean | | True False |
action_result.data.\*.preferredDataLocation | string | | |
action_result.data.\*.preferredLanguage | string | | |
action_result.data.\*.proxyAddresses.\* | string | | SMTP : team2@test.com |
action_result.data.\*.renewedDateTime | string | | 2018-01-30T09:43:13Z |
action_result.data.\*.resourceBehaviorOptions.\* | string | | |
action_result.data.\*.resourceProvisioningOptions.\* | string | | |
action_result.data.\*.securityEnabled | boolean | | True False |
action_result.data.\*.securityIdentifier | string | | S-2-22-2-123456789-1234567890-123456789-1234567890 |
action_result.data.\*.theme | string | | |
action_result.summary.total_groups | numeric | | |
summary.total_objects | numeric | | 1 |
summary.total_objects_successful | numeric | | 1 |

## action: 'list teams'

List all Microsoft Teams

Type: **investigate** <br>
Read only: **True**

#### Action Parameters

No parameters are required for this action

#### Action Output

DATA PATH | TYPE | CONTAINS | EXAMPLE VALUES
--------- | ---- | -------- | --------------
action_result.status | string | | success failure |
action_result.message | string | | |
action_result.data.\*.id | string | `ms teams group id` | a84b973e-ad51-4248-9a3e-df054415f026 |
action_result.data.\*.displayName | string | | TeamOne |
action_result.data.\*.createdDateTime | string | | 2018-02-05T21:42:33Z |
action_result.data.\*.visibility | string | | Public |
action_result.data.\*.classification | string | | |
action_result.data.\*.createdByAppId | string | | |
action_result.data.\*.deletedDateTime | string | | |
action_result.data.\*.description | string | | TeamOne |
action_result.data.\*.expirationDateTime | string | | |
action_result.data.\*.groupTypes.\* | string | | Unified |
action_result.data.\*.isAssignableToRole | boolean | | True False |
action_result.data.\*.isManagementRestricted | boolean | | True False |
action_result.data.\*.mail | string | `email` | test@test.com |
action_result.data.\*.mailEnabled | boolean | | True False |
action_result.data.\*.mailNickname | string | | TeamOne |
action_result.data.\*.membershipRule | string | | |
action_result.data.\*.membershipRuleProcessingState | string | | |
action_result.data.\*.onPremisesDomainName | string | `domain` | |
action_result.data.\*.onPremisesLastSyncDateTime | string | | |
action_result.data.\*.onPremisesNetBiosName | string | | |
action_result.data.\*.onPremisesSamAccountName | string | | |
action_result.data.\*.onPremisesSecurityIdentifier | string | | |
action_result.data.\*.onPremisesSyncEnabled | boolean | | True False |
action_result.data.\*.preferredDataLocation | string | | |
action_result.data.\*.preferredLanguage | string | | |
action_result.data.\*.proxyAddresses.\* | string | | SPO:SPO_2e56f4be-737f-418d-8dee-7d01911b91df@SPO_a417c578-c7ee-480d-a225-d48057e74df5 |
action_result.data.\*.renewedDateTime | string | | 2018-02-05T21:42:33Z |
action_result.data.\*.resourceProvisioningOptions.\* | string | | Team |
action_result.data.\*.securityEnabled | boolean | | True False |
action_result.data.\*.securityIdentifier | string | | S-1-12-1-2823526206-1112059217-98516634-653268292 |
action_result.data.\*.theme | string | | |
action_result.data.\*.writebackConfiguration.isEnabled | boolean | | True False |
action_result.data.\*.writebackConfiguration.onPremisesGroupType | string | | |
action_result.summary.total_teams | numeric | | |
summary.total_objects | numeric | | 1 |
summary.total_objects_successful | numeric | | 1 |

## action: 'create meeting'

Create a microsoft teams meeting

Type: **generic** <br>
Read only: **False**

When <b>add_calendar_event</b> is false, the action creates a standalone one-hour meeting starting now, defaulting an empty subject to <b>Microsoft Teams Meeting</b>. Description, time, and attendee inputs are ignored. When true, start and end times are required; the action creates a Teams-enabled calendar event and sends invitations to the attendees.

#### Action Parameters

PARAMETER | REQUIRED | DESCRIPTION | TYPE | CONTAINS
--------- | -------- | ----------- | ---- | --------
**add_calendar_event** | optional | Create a calendar event for the meeting or not | boolean | |
**subject** | optional | Meeting subject; defaults to Microsoft Teams Meeting when blank | string | |
**description** | optional | Description of the meeting | string | |
**start_time** | optional | Calendar event start time; ignored without a calendar event | string | |
**end_time** | optional | Calendar event end time; ignored without a calendar event | string | |
**attendees** | optional | Email-id of the users to send the meeting invitation | string | `email` |

#### Action Output

DATA PATH | TYPE | CONTAINS | EXAMPLE VALUES
--------- | ---- | -------- | --------------
action_result.status | string | | success failure |
action_result.message | string | | |
action_result.parameter.add_calendar_event | boolean | | |
action_result.parameter.subject | string | | |
action_result.parameter.description | string | | |
action_result.parameter.start_time | string | | |
action_result.parameter.end_time | string | | |
action_result.parameter.attendees | string | `email` | |
action_result.data.\*.odata.context | string | `url` | https://graph.microsoft.com/v1.0/$metadata#users('hu45nfhf-df19-47a1-8e8c-fcd234cb5f6f')/calendar/events/$entity https://graph.microsoft.com/v1.0/$metadata#users('hu45nfhf-df19-47a1-8e8c-fcd234cb5f6f')/onlineMeetings/$entity |
action_result.data.\*.odata.etag | string | | W/"07XhOkNngkCkqoNfY+k/jQAFHNmDaQ==" |
action_result.data.\*.allowNewTimeProposals | boolean | | True False |
action_result.data.\*.attendees.\*.emailAddress.address | string | `email` | test@abc.com |
action_result.data.\*.attendees.\*.emailAddress.name | string | | Test User |
action_result.data.\*.attendees.\*.status.response | string | | none |
action_result.data.\*.attendees.\*.status.time | string | | 0001-01-01T00:00:00Z |
action_result.data.\*.attendees.\*.type | string | | required |
action_result.data.\*.body.content | string | | |
action_result.data.\*.body.contentType | string | | html |
action_result.data.\*.bodyPreview | string | | .........................................................................................................................................\\r\\nJoin Teams Meeting\\r\\nen-US\\r\\nhttps://teams.microsoft.com/l/meetup-join/19%3ameeting_ZDljMDhjMDAtNWI2Yy00MGUxLWExYjUtYT |
action_result.data.\*.changeKey | string | | 07XhOkNngkCkqoNfY+k/jQAFHNmDaQ== |
action_result.data.\*.createdDateTime | string | | 2022-04-22T10:51:54.9092527Z |
action_result.data.\*.end.dateTime | string | | 2022-04-23T12:40:00.0000000 |
action_result.data.\*.end.timeZone | string | | Pacific Standard Time |
action_result.data.\*.hasAttachments | boolean | | True False |
action_result.data.\*.hideAttendees | numeric | | False |
action_result.data.\*.iCalUId | string | | sample-calendar-event-ical-uid |
action_result.data.\*.id | string | | sample-calendar-event-id |
action_result.data.\*.importance | string | | normal |
action_result.data.\*.isAllDay | boolean | | True False |
action_result.data.\*.isCancelled | boolean | | True False |
action_result.data.\*.isDraft | boolean | | True False |
action_result.data.\*.isOnlineMeeting | boolean | | True False |
action_result.data.\*.isOrganizer | boolean | | True False |
action_result.data.\*.isReminderOn | boolean | | True False |
action_result.data.\*.lastModifiedDateTime | string | | 2022-04-22T10:51:56.5665393Z |
action_result.data.\*.location.displayName | string | | Meeting Room1 |
action_result.data.\*.location.locationType | string | | default |
action_result.data.\*.location.uniqueIdType | string | | unknown |
action_result.data.\*.occurrenceId | string | | |
action_result.data.\*.onlineMeeting.joinUrl | string | `url` | https://teams.microsoft.com/l/meetup-join/19%3ameeting_ZDljMDhjMDAtNWI2Yy00MGUxLWExYjUtYThjNzMwNDc4NzZj%40thread.v2/0?context=%7b%22Tid%22%3a%22140fe46d-819d-4b6d-b7ef-1c0a8270f4f0%22%2c%22Oid%22%3a%22eeb3645f-df19-47a1-8e8c-fcd234cb5f6f%22%7d |
action_result.data.\*.onlineMeetingProvider | string | | teamsForBusiness |
action_result.data.\*.onlineMeetingUrl | string | | |
action_result.data.\*.organizer.upn | string | `email` | test@abc.com |
action_result.data.\*.organizer.role | string | | presenter |
action_result.data.\*.organizer.identity.user.id | string | | hu45nfhf-df19-47a1-8e8c-fcd234cb5f6f |
action_result.data.\*.organizer.identity.user.tenantId | string | | 149y9r6d-819d-4b6d-b7ef-1c0a827792970f4f0 |
action_result.data.\*.organizer.identity.user.displayName | string | | |
action_result.data.\*.organizer.identity.user.registrantId | string | | |
action_result.data.\*.organizer.identity.user.identityProvider | string | | AAD |
action_result.data.\*.organizer.identity.guest | string | | |
action_result.data.\*.organizer.identity.phone | string | | |
action_result.data.\*.organizer.identity.device | string | | |
action_result.data.\*.organizer.identity.acsUser | string | | |
action_result.data.\*.organizer.identity.encrypted | string | | |
action_result.data.\*.organizer.identity.spoolUser | string | | |
action_result.data.\*.organizer.identity.onPremises | string | | |
action_result.data.\*.organizer.identity.application | string | | |
action_result.data.\*.organizer.identity.applicationInstance | string | | |
action_result.data.\*.organizer.identity.acsApplicationInstance | string | | |
action_result.data.\*.organizer.identity.spoolApplicationInstance | string | | |
action_result.data.\*.originalEndTimeZone | string | | Pacific Standard Time |
action_result.data.\*.originalStartTimeZone | string | | Pacific Standard Time |
action_result.data.\*.recurrence | string | | |
action_result.data.\*.reminderMinutesBeforeStart | numeric | | 15 |
action_result.data.\*.responseRequested | boolean | | True False |
action_result.data.\*.responseStatus.response | string | | organizer |
action_result.data.\*.responseStatus.time | string | | 0001-01-01T00:00:00Z |
action_result.data.\*.sensitivity | string | | normal |
action_result.data.\*.seriesMasterId | string | | |
action_result.data.\*.showAs | string | | busy |
action_result.data.\*.start.dateTime | string | | 2022-04-23T12:30:00.0000000 |
action_result.data.\*.start.timeZone | string | | Pacific Standard Time |
action_result.data.\*.subject | string | | My Code Review |
action_result.data.\*.transactionId | string | | |
action_result.data.\*.type | string | | singleInstance |
action_result.data.\*.webLink | string | `url` | https://outlook.office365.com/owa/?itemid=AQMkAGYxNGJmOWQyLTlhMjctNGRiOS1iODU0LTA1ZWE3ZmQ3NDU3MQBGAAADeDDJKaEf4EihMWU6SZgKbAcA07XhOkNngkCkqoNfY%2Bk%2FjQAAAgENAAAA07XhOkNngkCkqoNfY%2Bk%2FjQAFHbOt%2BAAAAA%3D%3D&exvsurl=1&path=/calendar/item |
action_result.data.\*.joinUrl | string | `url` | https://teams.microsoft.com/l/meetup-join/19%3ameeting_MjViZWE2ODItM2UyNi00YjdhLWJhOGUtN2FmYWQwM2NkOTJm%40thread.v2/0?context=%7b%22Tid%22%3a%22140fe46d-819d-4b6d-b7ef-1c0a8270f4f0%22%2c%22Oid%22%3a%22eeb3645f-df19-47a1-8e8c-fcd234cb5f6f%22%7d |
action_result.data.\*.chatInfo.threadId | string | | 19:meeting_MjViZWE2ODItM2UyNi00YjdhLWJhOGUtN2FmYWQwM2NkOTJm@thread.v2 |
action_result.data.\*.chatInfo.messageId | string | | 0 |
action_result.data.\*.chatInfo.replyChainMessageId | string | | |
action_result.data.\*.externalId | string | | |
action_result.data.\*.joinWebUrl | string | `url` | https://teams.microsoft.com/l/meetup-join/19%3ameeting_MjViZWE2ODItM2UyNi00YjdhLWJhOGUtN2FmYWQwM2NkOTJm%40thread.v2/0?context=%7b%22Tid%22%3a%22140fe46d-819d-4b6d-b7ef-1c0a8270f4f0%22%2c%22Oid%22%3a%22eeb3645f-df19-47a1-8e8c-fcd234cb5f6f%22%7d |
action_result.data.\*.endDateTime | string | | 2022-04-28T13:11:55.0940461Z |
action_result.data.\*.isBroadcast | numeric | | False |
action_result.data.\*.meetingCode | string | | 230408462435 |
action_result.data.\*.meetingInfo | string | | |
action_result.data.\*.participants.organizer.upn | string | `email` | test@abc.com |
action_result.data.\*.participants.organizer.role | string | | presenter |
action_result.data.\*.participants.organizer.identity.user.id | string | | hu45nfhf-df19-47a1-8e8c-fcd234cb5f6f |
action_result.data.\*.participants.organizer.identity.user.tenantId | string | | 149y9r6d-819d-4b6d-b7ef-1c0a827792970f4f0 |
action_result.data.\*.participants.organizer.identity.user.displayName | string | | |
action_result.data.\*.participants.organizer.identity.user.registrantId | string | | |
action_result.data.\*.participants.organizer.identity.user.identityProvider | string | | AAD |
action_result.data.\*.participants.organizer.identity.guest | string | | |
action_result.data.\*.participants.organizer.identity.phone | string | | |
action_result.data.\*.participants.organizer.identity.device | string | | |
action_result.data.\*.participants.organizer.identity.acsUser | string | | |
action_result.data.\*.participants.organizer.identity.encrypted | string | | |
action_result.data.\*.participants.organizer.identity.spoolUser | string | | |
action_result.data.\*.participants.organizer.identity.onPremises | string | | |
action_result.data.\*.participants.organizer.identity.application | string | | |
action_result.data.\*.participants.organizer.identity.applicationInstance | string | | |
action_result.data.\*.participants.organizer.identity.acsApplicationInstance | string | | |
action_result.data.\*.participants.organizer.identity.spoolApplicationInstance | string | | |
action_result.data.\*.startDateTime | string | | 2022-04-28T12:11:55.0940461Z |
action_result.data.\*.joinInformation.content | string | | |
action_result.data.\*.joinInformation.contentType | string | | html |
action_result.data.\*.allowMeetingChat | string | | enabled |
action_result.data.\*.creationDateTime | string | | 2022-04-28T12:11:55.7803555Z |
action_result.data.\*.allowedPresenters | string | | everyone |
action_result.data.\*.audioConferencing | string | | |
action_result.data.\*.autoAdmittedUsers | string | | everyoneInCompany |
action_result.data.\*.broadcastSettings | string | | |
action_result.data.\*.lobbyBypassSettings.scope | string | | organization |
action_result.data.\*.lobbyBypassSettings.isDialInBypassEnabled | boolean | | True False |
action_result.data.\*.recordAutomatically | boolean | | True False |
action_result.data.\*.isEntryExitAnnounced | boolean | | True False |
action_result.data.\*.joinMeetingIdSettings.isPasscodeRequired | boolean | | True False |
action_result.data.\*.joinMeetingIdSettings.joinMeetingId | string | | |
action_result.data.\*.joinMeetingIdSettings.passcode | string | | |
action_result.data.\*.videoTeleconferenceId | string | | |
action_result.data.\*.allowTeamworkReactions | boolean | | True False |
action_result.data.\*.allowAttendeeToEnableMic | boolean | | True False |
action_result.data.\*.allowAttendeeToEnableCamera | boolean | | True False |
action_result.data.\*.outerMeetingAutoAdmittedUsers | string | | |
summary.total_objects | numeric | | 1 |
summary.total_objects_successful | numeric | | 1 |

## action: 'get channel message'

Get message in a channel

Type: **investigate** <br>
Read only: **True**

#### Action Parameters

PARAMETER | REQUIRED | DESCRIPTION | TYPE | CONTAINS
--------- | -------- | ----------- | ---- | --------
**group_id** | required | ID of group | string | `ms teams group id` |
**channel_id** | required | ID of channel | string | `ms teams channel id` |
**message_id** | required | ID of message | string | |

#### Action Output

DATA PATH | TYPE | CONTAINS | EXAMPLE VALUES
--------- | ---- | -------- | --------------
action_result.status | string | | success failure |
action_result.message | string | | |
action_result.parameter.group_id | string | `ms teams group id` | |
action_result.parameter.channel_id | string | `ms teams channel id` | |
action_result.parameter.message_id | string | | |
action_result.data.\*.id | string | | 1517826451101 |
action_result.data.\*.odata.type | string | | #microsoft.graph.teamworkUserIdentity |
action_result.data.\*.body.content | string | | test message |
action_result.data.\*.body.contentType | string | | html |
action_result.data.\*.createdDateTime | string | | 2021-03-12T06:02:01.352Z |
action_result.data.\*.deletedDateTime | string | | |
action_result.data.\*.etag | string | | 1615528921352 |
action_result.data.\*.eventDetail | string | | |
action_result.data.\*.importance | string | | normal |
action_result.data.\*.lastEditedDateTime | string | | |
action_result.data.\*.lastModifiedDateTime | string | | 2021-03-12T06:02:01.352Z |
action_result.data.\*.locale | string | | |
action_result.data.\*.messageType | string | | message |
action_result.data.\*.policyViolation | string | | |
action_result.data.\*.replyToId | string | | |
action_result.data.\*.subject | string | | |
action_result.data.\*.summary | string | | |
action_result.data.\*.webUrl | string | | |
action_result.data.\*.from.user.id | string | | hu45nfhf-df19-47a1-8e8c-fcd234cb5f6f |
action_result.data.\*.from.user.tenantId | string | | 149y9r6d-819d-4b6d-b7ef-1c0a827792970f4f0 |
action_result.data.\*.from.user.odata.type | string | | #microsoft.graph.teamworkUserIdentity |
action_result.data.\*.from.user.displayName | string | | Test User |
action_result.data.\*.from.user.userIdentityType | string | | aadUser |
action_result.data.\*.from.device | string | | |
action_result.data.\*.from.application | string | | |
action_result.data.\*.chatId | string | | |
action_result.data.\*.channelIdentity.teamId | string | | hfyr6hdhyr6s-d42a-452b-9155-379764077e25 |
action_result.data.\*.channelIdentity.channelId | string | | 10:2daiuhf4c29f6d7041eca70b67979r245437@thread.v2 |
summary.total_objects | numeric | | 1 |
summary.total_objects_successful | numeric | | 1 |

## action: 'get chat message'

Get message in a chat

Type: **investigate** <br>
Read only: **True**

#### Action Parameters

PARAMETER | REQUIRED | DESCRIPTION | TYPE | CONTAINS
--------- | -------- | ----------- | ---- | --------
**chat_id** | required | ID of chat | string | `ms teams chat id` |
**message_id** | required | ID of message | string | |

#### Action Output

DATA PATH | TYPE | CONTAINS | EXAMPLE VALUES
--------- | ---- | -------- | --------------
action_result.status | string | | success failure |
action_result.message | string | | |
action_result.parameter.chat_id | string | `ms teams chat id` | |
action_result.parameter.message_id | string | | |
action_result.data.\*.id | string | | 1517826451101 |
action_result.data.\*.odata.type | string | | |
action_result.data.\*.body.content | string | | test message |
action_result.data.\*.body.contentType | string | | text |
action_result.data.\*.createdDateTime | string | | 2021-03-12T06:02:01.352Z |
action_result.data.\*.deletedDateTime | string | | |
action_result.data.\*.etag | string | | 1615528921765 |
action_result.data.\*.from.application | string | | |
action_result.data.\*.from.device | string | | |
action_result.data.\*.from.user.odata.type | string | | |
action_result.data.\*.from.user.displayName | string | | Test User |
action_result.data.\*.from.user.id | string | | hu45nfhf-df19-47a1-8e8c-fcd234cb5f6f |
action_result.data.\*.from.user.userIdentityType | string | | aadUser |
action_result.data.\*.from.user.tenantId | string | | aadUser |
action_result.data.\*.importance | string | | normal |
action_result.data.\*.lastEditedDateTime | string | | |
action_result.data.\*.lastModifiedDateTime | string | | 2021-03-12T06:02:01.352Z |
action_result.data.\*.locale | string | | |
action_result.data.\*.messageType | string | | message |
action_result.data.\*.policyViolation | string | | |
action_result.data.\*.replyToId | string | | |
action_result.data.\*.subject | string | | |
action_result.data.\*.summary | string | | |
action_result.data.\*.webUrl | string | | |
action_result.data.\*.chatId | string | | 10:1c06006a-1885-401b-8dd2-b23e21dtest1_cbb6948d6abeeac89ae@unq.gbl.spaces |
action_result.data.\*.attachments.\*.id | string | | 1722330920100 |
action_result.data.\*.attachments.\*.name | string | | |
action_result.data.\*.attachments.\*.content | string | | {"messageId":"1722330920117","messagePreview":"How are you?","messageSender":{"application":null,"device":null,"user":{"userIdentityType":"aadUser","tenantId":"149y9r6d-819d-4b6d-b7ef-1c0a827792970f4f0","id":"hu45nfhf-df19-47a1-8e8c-fcd234cb5f6f","displayName":"Test User"}}} |
action_result.data.\*.attachments.\*.contentUrl | string | | |
action_result.data.\*.attachments.\*.teamsAppId | string | | |
action_result.data.\*.attachments.\*.contentType | string | | messageReference |
action_result.data.\*.attachments.\*.thumbnailUrl | string | | |
action_result.data.\*.eventDetail | string | | |
action_result.data.\*.channelIdentity | string | | |
summary.total_objects | numeric | | 1 |
summary.total_objects_successful | numeric | | 1 |

## action: 'get response message'

Find quote replies to a message in a chat

Type: **investigate** <br>
Read only: **True**

#### Action Parameters

PARAMETER | REQUIRED | DESCRIPTION | TYPE | CONTAINS
--------- | -------- | ----------- | ---- | --------
**chat_id** | required | ID of chat | string | `ms teams chat id` |
**message_id** | required | The ID of the message to be replied to | string | |

#### Action Output

DATA PATH | TYPE | CONTAINS | EXAMPLE VALUES
--------- | ---- | -------- | --------------
action_result.status | string | | success failure |
action_result.message | string | | |
action_result.parameter.chat_id | string | `ms teams chat id` | |
action_result.parameter.message_id | string | | |
action_result.data.\*.id | string | | 1517826451101 |
action_result.data.\*.body.message_reply | string | | try it |
action_result.data.\*.body.content | string | | test message |
action_result.data.\*.body.contentType | string | | text |
action_result.data.\*.contain_attachment | string | | |
action_result.data.\*.odata.type | string | | |
action_result.data.\*.createdDateTime | string | | 2021-03-12T06:02:01.352Z |
action_result.data.\*.deletedDateTime | string | | |
action_result.data.\*.etag | string | | 1615528921100 |
action_result.data.\*.from.application | string | | |
action_result.data.\*.from.device | string | | |
action_result.data.\*.from.user.odata.type | string | | |
action_result.data.\*.from.user.displayName | string | | Test User |
action_result.data.\*.from.user.id | string | | hu45nfhf-df19-47a1-8e8c-fcd234cb5f6f |
action_result.data.\*.from.user.userIdentityType | string | | aadUser |
action_result.data.\*.from.user.tenantId | string | | aadUser |
action_result.data.\*.importance | string | | normal |
action_result.data.\*.lastEditedDateTime | string | | |
action_result.data.\*.lastModifiedDateTime | string | | 2021-03-12T06:02:01.352Z |
action_result.data.\*.locale | string | | |
action_result.data.\*.messageType | string | | message |
action_result.data.\*.policyViolation | string | | |
action_result.data.\*.replyToId | string | | |
action_result.data.\*.subject | string | | |
action_result.data.\*.summary | string | | |
action_result.data.\*.webUrl | string | | |
action_result.data.\*.chatId | string | | 10:1c06006a-1885-401b-8dd2-b23e21dtest1_cbb6948d6abeeac89ae@unq.gbl.spaces |
action_result.data.\*.attachments.\*.id | string | | 1722330920117 |
action_result.data.\*.attachments.\*.name | string | | |
action_result.data.\*.attachments.\*.content | string | | {"messageId":"1722330920117","messagePreview":"How are you?","messageSender":{"application":null,"device":null,"user":{"userIdentityType":"aadUser","tenantId":"149y9r6d-819d-4b6d-b7ef-1c0a827792970f4f0","id":"eeb3645f-df19-47a1-8e8c-fcd234cbuste","displayName":"Test User"}}} |
action_result.data.\*.attachments.\*.contentUrl | string | | |
action_result.data.\*.attachments.\*.teamsAppId | string | | |
action_result.data.\*.attachments.\*.contentType | string | | messageReference |
action_result.data.\*.attachments.\*.thumbnailUrl | string | | |
action_result.data.\*.eventDetail | string | | |
action_result.data.\*.channelIdentity | string | | |
summary.total_objects | numeric | | 1 |
summary.total_objects_successful | numeric | | 1 |

______________________________________________________________________

Auto-generated Splunk SOAR Connector documentation.

Copyright 2026 Splunk Inc.

Licensed under the Apache License, Version 2.0 (the "License");
you may not use this file except in compliance with the License.
You may obtain a copy of the License at

http://www.apache.org/licenses/LICENSE-2.0

Unless required by applicable law or agreed to in writing,
software distributed under the License is distributed on an "AS IS" BASIS,
WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
See the License for the specific language governing permissions and limitations under the License.
