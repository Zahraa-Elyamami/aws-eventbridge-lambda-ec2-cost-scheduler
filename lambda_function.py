import os
import boto3

ec2 = boto3.client('ec2')
sns = boto3.client('sns')

def lambda_handler(event, context):
    # 1. Find ONLY 'running' instances tagged with Environment=Dev
    filters = [
        {'Name': 'tag:Environment', 'Values': ['Dev']},
        {'Name': 'instance-state-name', 'Values': ['running']}
    ]
    
    response = ec2.describe_instances(Filters=filters)
    
    instances_to_stop = []
    for reservation in response['Reservations']:
        for instance in reservation['Instances']:
            instances_to_stop.append(instance['InstanceId'])
            
    # 2. Stop matching Dev instances and send SNS report
    if instances_to_stop:
        ec2.stop_instances(InstanceIds=instances_to_stop)
        message = f"FinOps Auto-Stop Executed: Stopped {len(instances_to_stop)} running Dev instance(s): {', '.join(instances_to_stop)}. Production instances were left untouched."
        print(message)
        
        sns_arn = os.environ.get('SNS_TOPIC_ARN')
        if sns_arn:
            sns.publish(
                TopicArn=sns_arn,
                Subject="AWS FinOps Report: Nightly Dev EC2 Auto-Stop",
                Message=message
            )
        return {'statusCode': 200, 'stopped_instances': instances_to_stop}
        
    print("No running Dev instances found. Nothing to stop.")
    return {'statusCode': 200, 'stopped_instances': []}
