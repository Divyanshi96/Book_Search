[14:15] Samanyu Chopra
from flask import Flask, jsonify, request
 
app = Flask(__name__)
 
tasks = []
 
@app.route('/tasks', methods=['GET'])

def get_tasks():

    return jsonify(tasks)
 
@app.route('/tasks/<int:task_id>', methods=['GET'])

def get_task(task_id):

    task = next((task for task in tasks if task['id'] == task_id), None)

    if task:

        return jsonify(task)

    else:

        return jsonify({'error': 'Task not found'}), 404
 
@app.route('/tasks', methods=['POST'])

def create_task():

    data = request.json

    task = {

        'id': len(tasks) + 1,

        'title': data['title'],

        'description': data['description'],

        'completed': False,

        'subtasks': [{'id': i + 1, 'title': sub['title'], 'description': sub['description'], 'completed': False}

                      for i, sub in enumerate(data.get('subtasks', []))]

    }

    tasks.append(task)

    return jsonify(task), 201
 
@app.route('/tasks/<int:task_id>', methods=['PUT'])

def update_task(task_id):

    data = request.json

    task = next((task for task in tasks if task['id'] == task_id), None)

    if task:

        task['title'] = data['title']

        task['description'] = data['description']

        task['category'] = data.get('category', task['category'])

        return jsonify(task)

    else:

        return jsonify({'error': 'Task not found'}), 404
 
@app.route('/tasks/<int:task_id>/delete', methods=['DELETE'])

def delete_task(task_id):

    global tasks

    tasks = [task for task in tasks if task['id'] != task_id]

    return jsonify({'message': 'Task deleted successfully'})
 
@app.route('/tasks/<int:task_id>/complete', methods=['PUT'])

def complete_task(task_id):

    task = next((task for task in tasks if task['id'] == task_id), None)

    if task:

        task['completed'] = True

        return jsonify(task)

    else:

        return jsonify({'error': 'Task not found'}), 404
 
@app.route('/tasks/<int:task_id>/subtasks/<int:subtask_id>/complete', methods=['PUT'])

def complete_subtask(task_id, subtask_id):

    task = next((task for task in tasks if task['id'] == task_id), None)

    if task:

        subtask = next((sub for sub in task['subtasks'] if sub['id'] == subtask_id), None)

        if subtask:

            subtask['completed'] = True

            return jsonify(subtask)

        else:

            return jsonify({'error': 'Subtask not found'}), 404

    else:

        return jsonify({'error': 'Task not found'}), 404
 
if __name__ == '__main__':

    app.run(debug=True)

 