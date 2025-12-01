"""Flask web application for Calculator with History."""

from flask import Flask, render_template, request, jsonify, session
from main import CalculatorWithHistory
import os

app = Flask(__name__)
app.secret_key = os.environ.get('SECRET_KEY', 'dev-secret-key-change-in-production')

# Store calculator instances per session
calculators = {}


def get_calculator():
    """Get or create calculator instance for current session."""
    session_id = session.get('session_id')
    if not session_id:
        import uuid
        session_id = str(uuid.uuid4())
        session['session_id'] = session_id
    
    if session_id not in calculators:
        calculators[session_id] = CalculatorWithHistory()
    
    return calculators[session_id]


@app.route('/')
def index():
    """Render main calculator page."""
    return render_template('index.html')


@app.route('/calculate', methods=['POST'])
def calculate():
    """Perform calculation based on operation."""
    try:
        data = request.get_json()
        operation = data.get('operation')
        
        calc = get_calculator()
        
        if operation == 'add':
            a = float(data.get('a'))
            b = float(data.get('b'))
            result = calc.add(a, b)
        elif operation == 'subtract':
            a = float(data.get('a'))
            b = float(data.get('b'))
            result = calc.subtract(a, b)
        elif operation == 'multiply':
            a = float(data.get('a'))
            b = float(data.get('b'))
            result = calc.multiply(a, b)
        elif operation == 'divide':
            a = float(data.get('a'))
            b = float(data.get('b'))
            result = calc.divide(a, b)
        elif operation == 'power':
            base = float(data.get('base'))
            exponent = float(data.get('exponent'))
            result = calc.power(base, exponent)
        elif operation == 'square_root':
            number = float(data.get('number'))
            result = calc.square_root(number)
        else:
            return jsonify({'error': 'Unknown operation'}), 400
        
        return jsonify({
            'success': True,
            'result': result
        })
    
    except ValueError as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 400
    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'Unexpected error: {str(e)}'
        }), 500


@app.route('/history', methods=['GET'])
def get_history():
    """Get calculation history."""
    try:
        count = request.args.get('count', default=10, type=int)
        calc = get_calculator()
        history = calc.get_history(count)
        
        # Format history for JSON response
        formatted_history = []
        for op in history:
            formatted_history.append({
                'operation': op['operation'],
                'operands': op['operands'],
                'result': op['result'],
                'timestamp': op['timestamp'].isoformat()
            })
        
        return jsonify({
            'success': True,
            'history': formatted_history
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/history/clear', methods=['POST'])
def clear_history():
    """Clear calculation history."""
    try:
        calc = get_calculator()
        calc.clear_history()
        return jsonify({
            'success': True,
            'message': 'History cleared successfully'
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/statistics', methods=['GET'])
def get_statistics():
    """Get calculation statistics."""
    try:
        calc = get_calculator()
        stats = calc.get_statistics()
        return jsonify({
            'success': True,
            'statistics': stats
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint for testing."""
    return jsonify({
        'status': 'healthy',
        'message': 'Calculator API is running'
    })


if __name__ == '__main__':
    app.run(debug=True, host='127.0.0.1', port=5000)
